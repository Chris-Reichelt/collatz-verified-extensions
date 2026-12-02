// Enumerate all 10- and 11-run parity words, split at cumulative even
// length S3. Exact modular buckets are indexed by the full right residue.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
#include <gmpxx.h>
#include <omp.h>

using U = unsigned __int128;
using Word = std::uint64_t;

struct Sums {
    int M, B, bits;
    U mask, limit;
    U p[121][121]{}, start[121][121]{};

    Sums(int m, int b) : M(m), B(b), bits(std::min(22,m-b)),
                         mask((U(1)<<m)-1), limit(U(1)<<b) {
        // 3*inv3 = 1 + h*2^M, h=1 when M is odd and h=2 otherwise.
        U inv3 = (1+(U(1+(M%2==0))<<M))/3;
        if ((3*inv3&mask)!=1) throw std::logic_error("inverse");
        U value=1;
        for (int k=1;k<m;++k) {
            value=(2*value*inv3)&mask;
            for (int s=0;s<m;++s) {
                p[s][k]=(value<<s)&mask;
                start[s][k]=value-p[s][k];
            }
        }
        // Row M stays zero: the sentinel for an even-ending word.
    }
    int key(U x) const {return int((x&mask)>>(M-bits));}
};

struct Entry {
    Word hi,lo;
    int k4,next;
};
struct Result {
    std::vector<U> hits;
    int longest=0;
    Word queries=0;
};

static int reaches_verified_region(U n) {
    mpz_class z=static_cast<Word>(n>>64);
    z<<=64;
    z+=static_cast<Word>(n);
    int steps=0;
    while (mpz_sizeinbase(z.get_mpz_t(),2)>71 && steps<100000) {
        if (mpz_odd_p(z.get_mpz_t())) z=3*z+1;
        z>>=1;
        ++steps;
    }
    if (mpz_sizeinbase(z.get_mpz_t(),2)>71) std::abort();
    return steps;
}

struct Buckets {
    const Sums& a;
    std::vector<int> head;
    std::vector<Word> bitmap;
    std::vector<Entry> entries;

    explicit Buckets(const Sums& a) : a(a),head(1u<<a.bits,-1),
                                       bitmap((head.size()+63)/64) {}
    void fill(int s3) {
        std::fill(head.begin(),head.end(),-1);
        std::fill(bitmap.begin(),bitmap.end(),0);
        entries.clear();
        for (int k5=5;k5<=a.M-s3-2;++k5) {
            int end=a.M-k5-1;
            for (int s4=s3+1;s4<=end;++s4) {
                for (int k4=4;k4<k5;++k4) {
                    U r=a.p[s3][k4]-a.p[s4][k4]+a.p[s4][k5];
                    add(r,k4); // S5=M
                    for (int s5=s4+1;s5<=end;++s5) add(r-a.p[s5][k5],k4);
                }
            }
        }
    }
    void add(U right,int k4) {
        right&=a.mask;
        int key=a.key(right);
        if(entries.size()>=static_cast<unsigned>(std::numeric_limits<int>::max())) std::abort();
        entries.push_back({static_cast<Word>(right>>64),static_cast<Word>(right),k4,head[key]});
        head[key]=int(entries.size()-1);
        bitmap[unsigned(key)>>6]|=Word(1)<<(key&63);
    }
    void probe(int bucket,U left,int k3,Result& result) const {
        if ((bitmap[unsigned(bucket)>>6]&(Word(1)<<(bucket&63)))==0) return;
        for (int i=head[bucket];i>=0;i=entries[i].next) {
            const auto& e=entries[i];
            if (k3>=e.k4) continue;
            U x=(left+((U(e.hi)<<64)|e.lo)-1)&a.mask;
            if (x>=a.limit) continue;
            result.hits.push_back(x);
            result.longest=std::max(result.longest,reaches_verified_region(x));
        }
    }
    void scan(int s3,Result& result) {
        fill(s3);
        for (int s2=2;s2<s3;++s2) {
            for (int k3=3;k3<=a.M-s3-4;++k3) {
                U last=a.p[s2][k3]-a.p[s3][k3];
                for (int s1=1;s1<s2;++s1) {
                    for (int k2=2;k2<k3;++k2) {
                        U middle=last+a.p[s1][k2]-a.p[s2][k2];
                        result.queries+=k2-1;
                        for (int k1=1;k1<k2;++k1) {
                            U left=middle+a.start[s1][k1];
                            // x<2^B iff R belongs to [1-L,2^B-L]
                            // modulo 2^M. Width is less than one bucket.
                            int first=a.key(1-left), end=a.key(a.limit-left);
                            probe(first,left,k3,result);
                            if (end!=first) probe(end,left,k3,result);
                        }
                    }
                }
            }
        }
    }
};

int main(int argc,char** argv) {
    if(argc!=5) return 2;
    int b=std::atoi(argv[1]),m=std::atoi(argv[2]),threads=std::atoi(argv[3]);
    if(m<12||m>120||b<1||b>=m||threads<1||threads>8) return 2;
    Sums sums(m,b);
    std::vector<Result> parts(m);
    #pragma omp parallel num_threads(threads)
    {
        Buckets buckets(sums);
        #pragma omp for schedule(dynamic,1)
        for (int s3=3;s3<=m-7;++s3) buckets.scan(s3,parts[s3]);
    }
    std::vector<U> hits;
    int longest=0;
    Word queries=0;
    for (const auto& part:parts) {
        hits.insert(hits.end(),part.hits.begin(),part.hits.end());
        longest=std::max(longest,part.longest);
        queries+=part.queries;
    }
    std::sort(hits.begin(),hits.end());
    if (std::adjacent_find(hits.begin(),hits.end())!=hits.end()) return 3;
    std::ofstream out(argv[4],std::ios::binary);
    for (U x:hits) for(int j=0;j<16;++j,x>>=8) out.put(char(std::uint8_t(x)));
    out.close();
    if (!out) return 4;
    std::cout<<"B="<<b<<" M="<<m<<" S3=3.."<<m-7<<" queries="<<queries
             <<" distinct="<<hits.size()<<" unresolved=0 max_steps="<<longest<<"\n";
}
