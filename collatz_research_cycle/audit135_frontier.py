#!/usr/bin/env python3
"""Constrain a still-open m=135 cycle to one exact pair of step counts."""
from argparse import ArgumentParser
from functools import cache
from math import gcd
from pathlib import Path
import json
import re
import subprocess
import tempfile

from audit134 import ROOT,SCALE,F,ceiling,convergents,hash_file,logs,make_table,need,rows_from_release


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--repo",type=Path,default=ROOT.parent/"collatz-m130-k23-records")
    ap.add_argument("--release",type=Path,default=ROOT.parent)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    ladder=rows_from_release(args.release,args.repo)
    l2,h2=logs(3)
    l3,h3=logs(2)
    delta=ceiling(h3*F,l2)
    eps=ceiling(SCALE*F,(1<<71)*l2)
    need(h2<SCALE<l3 and h3*5<6*SCALE and h3*5<8*l2 and delta+eps<2*F and eps<F,"log prerequisites")
    for i,(r,b,m,bn) in enumerate(ladder):
        need((i==0 or b==ladder[i-1][3]) and b*F+(delta-F)*(m-r)-r*F+r*eps<bn*F,"ladder row")
    @cache
    def classical(b,n):
        v=b*F
        acc=0
        for _ in range(n):
            acc+=v
            v=ceiling(delta*v,F)-F+eps
        return ceiling(acc,F)
    @cache
    def chain(b,n):
        acc=0
        end=b
        remaining=n
        for r,start,M,bn in ladder:
            if end>start:continue
            if remaining<r:break
            acc+=M-r
            remaining-=r
            end=bn
        return min(classical(b,n),acc+classical(end,remaining))
    @cache
    def split(b,groups,n):
        if groups==1:return chain(b,n)
        return max(chain(b,k)+split(b,groups-1,n-k) for k in range(1,n-groups+2))
    m=135
    cf=convergents(l2,h2,l3,h3)
    filtered=0
    frontier=[]
    for i,(p,q,ll,lh) in enumerate(cf[:-1]):
        lam=min(abs(ll),abs(lh))
        if lam*(1<<71)>=m*SCALE:
            filtered+=1
            continue
        init=(ceiling(lam+m*SCALE,lam)-1).bit_length()
        E=max(12,cf[i+1][1].bit_length()+2)
        bound=min(chain(init,m),chain(init,m-1)+148*init*E**2)
        for b in (75,81,83,89):
            s=(lam*(1<<b)-m*SCALE)//(SCALE*((1<<(b-71))-1))+1
            if 1<=s<=m:bound=min(bound,split(b,s,m))
        if bound>=q:frontier.append((i,init,bound))
    need(frontier==[(43,81,488092444794641388082)],"frontier mismatch")
    Kmax=frontier[0][-1]
    p,q,ll,lh=cf[43]
    need(p==325919355854421968365 and q==205632218873398596256 and gcd(p,q)==1 and 0<ll<=lh,"convergent")
    t=cf[-1][1].bit_length()-1
    tail=(1<<m)*(41*(t+4)**2+10)
    need(t>=360 and tail<1<<t and m.bit_length()+1<=10,"Laurent tail")
    E=max(12,cf[44][1].bit_length()+2)
    def gate_at(j,b,lower_K):
        left=min(chain(81,j),chain(81,j-1)+148*b*E**2)
        right=min(chain(b,m-j),chain(b,m-j-1)+148*81*E**2)
        need(left+right<lower_K,f"failed gate at {j} for {lower_K}")
    # x0 is the least minimum; for immediate neighbors use the external threshold.
    weak=[71]*m
    for j in range(2,134):
        weak[j]=81 if j<=6 else 144
        gate_at(j,weak[j],q)
    lambda_upper=sum(SCALE>>b for b in weak)
    need(q*lambda_upper+Kmax*lh<l2 and q<=Kmax<3*q,"integer determinant")
    # The doubled lattice point admits stronger gates and a separate instance
    # of the same prefix search with lambda=2*lambda_43.
    strong=[0]+[81]*5+[144]*129
    for j in range(1,m):
        gate_at(j,strong[j],2*q)
    need(91*delta-F+eps<144*F,"one-step gate")
    strong[5]=91
    rem=[sum(SCALE>>b for b in strong[j:]) for j in range(m)]
    lo,hi=2*ll,2*lh
    need(lo>rem[1] and SCALE<(1<<73)*(lo-rem[1]) and (1<<73)*hi<2*(SCALE-hi),
         "initial cutoff or D<2")
    source=ROOT/"prefix134.cpp"
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        make_table(tmp/"prefix_constants.h",lo,hi,rem)
        binary=tmp/"check"
        subprocess.run(["g++","-std=c++17","-O3","-I",str(tmp),str(source),"-lgmpxx","-lgmp","-o",str(binary)],check=True)
        output=subprocess.check_output([binary],text=True)
    match=re.fullmatch(r"nodes=(\d+) max_depth=(\d+) direct_nodes=(\d+) candidates=(\d+) rejected=(\d+) survivors=(\d+)\n",output)
    need(match and int(match[4])==int(match[5]) and int(match[6])==0,"unexcluded double")
    report={"status":"PASS necessary condition only; m=135 itself remains open",
            "finite_intervals":219,"threshold_filtered":filtered,
            "closed_by_existing_bounds":218-filtered,"only_interval":43,"old_K_upper":Kmax,
            "allowed_K":q,"allowed_K_plus_L":p,"allowed_L":p-q,"ruled_out_K":2*q,
            "doubled_candidate_search":dict(zip(("nodes","max_depth","direct_nodes","candidates","rejected","survivors"),map(int,match.groups()))),
            "tail_power":t,"tail_numerator":tail,"scanner_sha256":hash_file(source)}
    output=json.dumps(report,indent=2)+"\n"
    if args.output:args.output.write_text(output)
    print(output,end="")

if __name__=="__main__": main()
