"""Independent exact checks of the m=135 case/constant generation and gate paths."""
import argparse
import math
import os
from fractions import Fraction as Q
from pathlib import Path
import re
from subprocess import run
from tempfile import TemporaryDirectory
import sys

BASE = Path(__file__).resolve().parents[2]
F, J = 2**52, 2**32
P, K = 325919355854421968365, 205632218873398596256


def log_interval(d):
    # ln((d+1)/(d-1)) using the Taylor series and an integer grid.
    scale = 2**1152
    count = 768
    val = sum((2*scale) // ((2*i+1)*d**(2*i+1)) for i in range(count))
    assert 2*scale*d*d < (2*count+1)*d**(2*count+1)*(d*d-1)
    return Q(val, scale), Q(val+count+1, scale)


def check_files(branch, mode):
    l2, u2 = log_interval(3)
    l3, u3 = log_interval(2)
    lo, hi = P*l2-K*u3, P*u2-K*l3
    assert 0 < lo < hi
    if mode == 'pair':
        gate = [89,90,92,92,98] + [144]*128
    else:
        gate = [81,89,90,92,92,98] + [144]*127 + [81]
    eta = hi+Q(1,2**gate[-1])
    g = 1+gate.index(144)
    rem = [sum((Q(1,2**v) for v in gate[i:]),Q(0)) for i in range(g)]
    assert all(lo>a for a in rem)
    h = (branch/'cluster_constants.h').read_text()
    assert int(re.search(r'run_count=(\d+)',h)[1])==g
    assert [int(x) for x in re.search(r'gates\[\]=\{([^}]+)',h)[1].split(',')]==[0]+gate[:g]
    assert int(re.search(r'lower_coeff=(\d+)',h)[1])==math.floor(J/(F*eta))
    assert list(map(int,re.findall(r'(\d+)ULL',re.search(r'upper_coeff[^;]+',h)[0])))==[math.ceil(Q(J,F)/(lo-a)) for a in rem]
    for name, is_upper in [('term',False),('sup',True)]:
        actual=list(map(int,re.findall(r'(\d+)ULL',re.search(name+r'\[76\]\[76\]=([^;]+)',h)[1])))
        expected=[min(8*F, (math.ceil if is_upper else math.floor)(Q(F*2**i,3**(j+int(not is_upper)))))
                  for i in range(76) for j in range(76)]
        assert actual==expected
    actual = [tuple(map(int,line.split())) for line in (branch/'cluster_cases.tsv').read_text().splitlines()]
    expected=[]
    if mode=='singleton':
        expected=[(0,0,0,1,max(2**71,math.ceil(1/eta-1)),math.floor(1/(lo-rem[0])),0,0)]
    else:
        for k in range(1,82):
            m=3**k
            for l in range(1,61):
                a=Q(m-2**k,2**(l+k))
                beta=Q(m,2**(l+k))
                low=max(2**71,math.ceil((1+a)/eta)-1,math.ceil(beta*2**71+a))
                high=min(2**81-1,math.floor((1+a)/(lo-rem[0])+a),math.floor(beta*(2**81-1)+a))
                # Compute the same y class through the inverse of 3^k modulo 2^l.
                residue=(m*pow(m,-1,2**l)-1)//2**l
                assert 0<=residue<m and (residue*2**l+1)%m==0
                first=low+(residue-low)%m
                if first<=high:
                    expected.append((k,l,residue,min(m,2**82+1),low,high,math.floor(F*a),math.ceil(F*a)))
    assert actual==expected
    print(f'{mode}: independently reproduced {len(actual)} classes and 2 x 76 x 76 coefficient tables',flush=True)


HOOK=r"""
#include <gmp.h>
#include <stdio.h>
#include <stdlib.h>
static int tap(mpz_srcptr x,mpz_srcptr b){
    int s=mpz_cmp(x,b);
    if(s<0) gmp_printf("%Zd\n",x);
    return s;
}
#undef mpz_cmp
#define mpz_cmp tap
#define main pinned_main
#include <terras_super_ladder.c>
#undef main
int main(int ac,char**av){
    int r=atoi(av[1]), b=atoi(av[2]), m=atoi(av[3]);
    if(r==2){PrecompP pc;precomp_init(&pc,b,m);count_hits_t23_precomp(&pc,b);precomp_clear(&pc);}
    else count_hits_exact(r,b,m,1);
    return 0;
}
"""

DIRECT=r"""
#define main production_main
#include <cluster_check.cpp>
#undef main
int main(){
    power3[0]=1;for(int j=1;j<=80;j++)power3[j]=3*power3[j-1];
    std::string v;
    while(std::cin >> v) std::cout << passes_gates(readwide(v)) << "\n";
}
"""


def compile_unit(work, name, code, includes, cpp=False):
    source = work/(name+('.cpp' if cpp else '.c'))
    source.write_text(code)
    exe=work/name
    cmd=['g++' if cpp else 'gcc','-O2','-fsanitize=undefined','-fno-sanitize-recover=all','-fopenmp']
    for folder in includes: cmd.extend(['-I',str(folder)])
    run([*cmd,str(source),'-lgmpxx','-lgmp','-lm','-o',str(exe)],check=True)
    return exe


def step(x):
    return (3*x+1)//2 if x&1 else x//2


def enumerate_runs(b,m,r):
    # Compose the inverse odd/even affine maps from the end of each parity
    # block. Unknown terminal value after M bits multiplies 2^M, so put it at 0.
    mask=2**m-1
    h=[pow(2*pow(3,-1,2**m),i,2**m) for i in range(m+1)]
    def walk(remaining, odd, slots, affine, offset):
        if odd: n=(offset+affine*(h[remaining]-1)) & mask
        else: n=offset
        if n<2**b: yield n
        if slots>1:
            for j in range(1,remaining):
                if odd:
                    a = (affine*h[j]) & mask
                    c = (offset-affine+a)&mask
                else:
                    a = (affine << j)&mask
                    c = offset
                yield from walk(remaining-j,not odd,slots-1,a,c)
    return set(walk(m,True,2*r-1,1,0))


def literal_starts(b,m,r):
    found=set()
    for n in range(1,2**b,2):
        x=n
        prev=0
        changes=0
        for _ in range(m):
            bit=x&1
            changes+=bit!=prev
            if changes>2*r-1:break
            prev=bit
            x=step(x)
        else: found.add(n)
    return found


def independent_gate(x,r):
    for _ in range(r):
        while x%2: x=(3*x+1)//2
        while x%2==0: x//=2
    return x


def reference_direct(n,mode):
    if not n&1:return False
    gates=([81,89,90,92,92,98] if mode=='singleton' else [89,90,92,92,98])+[144]*12
    for i in range(12):
        n=independent_gate(n,1)
        if n < 2**gates[i]:return False
    return True


def main():
    ap=argparse.ArgumentParser()
    here=Path(__file__).resolve().parent
    default_cycle=here if (here/'prepare_cluster.py').is_file() else BASE/'collatz_next_cycle'
    ap.add_argument('--cycle',type=Path,default=default_cycle)
    ap.add_argument('--repo',type=Path)
    ap.add_argument('--prior',type=Path)
    ap.add_argument('--oracle-source',type=Path)
    args=ap.parse_args()
    args.cycle=args.cycle.resolve()
    args.repo=(args.repo or args.cycle.parent/'collatz-m130-k23-records').resolve()
    if args.prior:
        os.environ['COLLATZ_PRIOR_CYCLE']=str(args.prior.resolve())
    sources=[here/'independent_local.cpp',here/'exact_local.cpp']
    oracle_source=args.oracle_source or next(s for s in sources if s.is_file())
    with TemporaryDirectory() as temp:
        work=Path(temp)
        for mode in ('pair','singleton'):
            branch=work/mode
            run([sys.executable,str(args.cycle/'prepare_cluster.py'),mode,str(branch)],check=True)
            check_files(branch,mode)
            direct=compile_unit(work,'direct_'+mode,DIRECT,[args.cycle,branch],True)
            starts={2**k-1 for k in range(1,128)}
            for k in range(52,107):
                for d in (3,5,7,17,31,61,16385):
                    starts.add((2**k)*d-1)
            starts.update(2**71+i for i in range(201))
            ordered=sorted(starts)
            expected=[reference_direct(n,mode) for n in ordered]
            native=run([str(direct)],input=''.join(f'{n}\n' for n in ordered),text=True,capture_output=True,check=True)
            assert list(map(int,native.stdout.split()))==expected
            assert any(expected) and not all(expected)
            print(f'{mode}: {len(ordered)} direct/GMP cases, {sum(expected)} passed all physical gates',flush=True)

        hook=compile_unit(work,'hook',HOOK,[args.repo/'src'])
        for b,m in ((11,13),(12,19),(14,25),(17,31)):
            for r in (2,3,4,5):
                got=list(map(int,run([str(hook),str(r),str(b),str(m)],capture_output=True,text=True,check=True).stdout.split()))
                exp=literal_starts(b,m,r)
                assert set(got)==exp and len(got)==len(exp)
        print('16 small prefix rows: exact accepted sets equal full forward scans, with no duplicate residues',flush=True)
        starts=large=worst=0
        for k in range(81,99):
            for d in range(1,2**(98-k)+1,2):
                n=2**k*d-1
                y=independent_gate(n,1)
                starts+=1
                if y>=2**144:
                    large+=1
                    extra=0
                    while y>=2**71 and extra<=100000:
                        y=step(y)
                        extra+=1
                    assert y<2**71
                    worst=max(worst,extra)
        assert (starts,large,worst)==(131072,32590,734)
        print(f'production r=1: {starts} long-odd starts, {large} high endpoints, maximum {worst} extra steps',flush=True)
        oracle=work/'exact_oracle'
        run(['g++','-O3','-std=c++17',str(oracle_source),'-lgmpxx','-lgmp','-o',str(oracle)],check=True)
        for r,b,m,tall,worst in ((2,92,94,13,422),(3,92,97,65,519),(4,90,103,6,399),(5,89,107,2,501)):
            exact_list=work/'oracle.txt'
            reference=run([str(oracle),str(r),str(b),str(m),str(exact_list)],check=True,capture_output=True,text=True).stdout
            if r<=3:
                via_runs=enumerate_runs(b,m,r)
                with exact_list.open() as f: assert via_runs==set(map(int,f))
            with (work/'hook.txt').open('w') as f:
                run([str(hook),str(r),str(b),str(m)],stdout=f,check=True)
            with (work/'hook.txt').open() as f: got=sorted(map(int,f))
            with exact_list.open() as f:
                assert all(n==int(line) for n,line in zip(got,f))
                assert f.readline()==''
            assert reference.strip()==f'r={r} B={b} M={m} distinct={len(got)} high={tall} unresolved=0 max_extra_steps={worst}'
            print(f'production r={r}: {len(got)} identical residues; {tall} endpoints >=2^144; latest hit below 2^71 after {worst} steps',flush=True)


if __name__=='__main__':
    main()
