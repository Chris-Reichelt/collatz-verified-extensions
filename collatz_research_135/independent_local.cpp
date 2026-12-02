// Independent two-bucket MITM for every local-gate prefix residue.
// All modular sums are kept exactly through M bits. No truncated term filter.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <gmpxx.h>

using U = unsigned __int128;
struct Entry { U sum; int last_k; int next; };
struct Oracle {
    int b, m;
    U mask, limit;
    std::vector<std::vector<U>> table;
    std::vector<int> heads;
    std::vector<Entry> entries;
    std::vector<U> found;
    int h=0, split=0, even_total=0;
    Oracle(int bound, int length): b(bound),m(length),mask((U(1)<<m)-1),limit(U(1)<<b),
        table(m+1,std::vector<U>(m+1)),heads(1u<<(m-b),-1) {
        // Exact inverse of 3 modulo 2^M, using 3v=1+e2^M, e=1 or 2.
        U two_m=U(1)<<m;
        U inv=((m&1 ? 1 : 2)*two_m+1)/3;
        if ((3*inv&mask)!=1) std::abort();
        U power=1;
        for(int k=1;k<m;++k) {
            power=(2*power*inv)&mask;
            for(int s=0;s<m;++s)table[k][s]=(power<<s)&mask;
        }
    }
    void accept(U z) {
        U n=(z-1)&mask;
        if(n<limit) found.push_back(n);
    }
    void add(U z,int k) {
        unsigned key=(unsigned)(z>>b);
        entries.push_back({z,k,heads[key]});
        heads[key]=(int)entries.size()-1;
    }
    void query(U right,int first_k) {
        // Values left with (left+right-1) mod 2^M < 2^B lie in one
        // modular interval of 2^B integers, hence meet at most two buckets.
        U first=(1-right)&mask, last=(limit-right)&mask;
        unsigned a=(unsigned)(first>>b), z=(unsigned)(last>>b);
        for(int pass=0;pass<1+(a!=z);++pass)
            for(int j=heads[pass?z:a];j!=-1;j=entries[j].next)
                if(entries[j].last_k<first_k) accept(entries[j].sum+right);
    }
    void build(int i,int prev_k,int prev_s,U total) {
        if(i==split) {
            for(int k=prev_k+1;k<m-even_total;++k)
                add((total+table[k][prev_s]-table[k][even_total])&mask,k);
            return;
        }
        for(int s=prev_s+1;s<even_total;++s)
            for(int k=prev_k+1;k<m-even_total;++k)
                build(i+1,k,s,(total+table[k][prev_s]-table[k][s])&mask);
    }
    void probe(int i,int prev_k,int prev_s,int first_k,U total) {
        for(int k=prev_k+1;k<m-prev_s;++k) {
            int first=first_k?first_k:k;
            U sum=total+table[k][prev_s];
            if(i==h) {
                // The parity word ends in even steps (sentinel S_h=M),
                // or ends in odd steps after positive evens up to S_h.
                query(sum&mask,first);
                for(int s=prev_s+1;s<m-k;++s)query((sum-table[k][s])&mask,first);
            } else {
                for(int s=prev_s+1;s<m-k;++s)
                    probe(i+1,k,s,first,(sum-table[k][s])&mask);
            }
        }
    }
    void scan(int r) {
        for(int k=1;k<m;++k) {
            accept(table[k][0]);
            for(int s=1;s<m-k;++s)accept(table[k][0]-table[k][s]);
        }
        for(h=2;h<r;++h) {
            split=h/2;
            for(even_total=split;even_total<m;++even_total) {
                std::fill(heads.begin(),heads.end(),-1);
                entries.clear();
                build(1,0,0,0);
                probe(split+1,split,even_total,0,0);
            }
        }
        std::sort(found.begin(),found.end());
        if(std::adjacent_find(found.begin(),found.end())!=found.end())std::abort();
    }
};

static mpz_class big(U x) {
    mpz_class v=(uint64_t)(x>>64);
    v<<=64;
    v+=(uint64_t)x;
    return v;
}
int main(int argc,char**argv) {
    if(argc!=4 && argc!=5)return 2;
    int r=std::atoi(argv[1]), b=std::atoi(argv[2]), m=std::atoi(argv[3]);
    if(r<2 || r>5 || b<1 || m<=b || m>=120 || m-b>22)return 2;
    Oracle oracle(b,m);
    oracle.scan(r);
    std::ofstream list;
    if(argc==5)list.open(argv[4]);
    unsigned high=0,worst=0;
    mpz_class floor=mpz_class(1)<<71, target=mpz_class(1)<<144;
    for(U n:oracle.found) {
        mpz_class y=big(n);
        if(argc==5)list<<y<<"\n";
        for(int j=0;j<r;++j) {
            while(mpz_odd_p(y.get_mpz_t())) { y=3*y+1; y>>=1; }
            while(mpz_even_p(y.get_mpz_t())) y>>=1;
        }
        if(y<target) continue;
        ++high;
        unsigned steps=0;
        while(y>=floor) {
            if(mpz_odd_p(y.get_mpz_t())) y=3*y+1;
            y>>=1;
            if(++steps>100000) std::abort();
        }
        worst=std::max(worst,steps);
    }
    std::cout<<"r="<<r<<" B="<<b<<" M="<<m<<" distinct="<<oracle.found.size()
             <<" high="<<high<<" unresolved=0 max_extra_steps="<<worst<<"\n";
}
