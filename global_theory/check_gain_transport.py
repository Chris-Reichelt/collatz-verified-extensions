"""Small exact checks of affine and ternary gain comparisons."""
from fractions import Fraction as F


def tmap(n):
    return (3*n+1)//2 if n%2 else n//2


def physical_tables(limit):
    gain, least = {}, {}
    paths = {}
    for start in range(1,limit+1):
        if start%3==0:continue
        n=start
        slope=F(1)
        seen=set()
        path=[]
        while n not in seen:
            seen.add(n)
            path.append((n,slope))
            if n<=limit:
                gain[n]=max(gain.get(n,F(1)),slope)
                least[n]=min(least.get(n,n),start)
            slope*=F(3,2) if n%2 else F(1,2)
            n=tmap(n)
            assert len(path)<2000
        assert n in (1,2)
        paths[start]=path
    # Only starts <=v can furnish a gain >=1 to v. Hence the census,
    # together with direct checked termination, gives global G(v),L(v).
    for n in gain:
        assert F(1)<=gain[n]<=F(n,least[n])
    checked=slack_pos=0
    for m,path in paths.items():
        accumulated=F(1)
        correction=F(1)
        for j,(x,g) in enumerate(path):
            if j and (x>limit or least[x]!=m):break
            if j==0 and least[m]!=m:break
            assert gain[m]==1
            assert accumulated==gain[x]/g
            assert 1<=accumulated<=correction
            assert x==m*g*correction
            checked+=1
            y=tmap(x)
            if y>limit or least[y]!=m:break
            branch=F(3,2) if x%2 else F(1,2)
            step_slack=gain[y]/(branch*gain[x])
            assert step_slack>=1
            slack_pos+=step_slack>1
            accumulated*=step_slack
            if x%2:correction*=1+F(1,3*x)
    return checked,slack_pos


def legal_rows(bits):
    # Root images of the two possible terminal ternary unit classes,
    # applying forward letters in REVERSE order to the inverse path.
    q=sum(bits)
    modulus=3**(q+1)
    inv2=pow(2,-1,modulus)
    classes=[]
    for x in (1,2):
        for b in reversed(bits):
            x=((3*x+1) if b else x)*inv2 %modulus
        classes.append(x)
    assert len(set(classes))==2 and all(x%3 for x in classes)
    return classes,modulus


def stop_words(t,threshold,strict=False):
    stack=[((),F(1))]
    stopped=[]
    while stack:
        word,g=stack.pop()
        if (g>threshold if strict else g>=threshold):
            stopped.append((word,g))
        elif len(word)<t:
            stack.extend([(word+(0,),g/2),(word+(1,),3*g/2)])
    return stopped


def test_ternary(t):
    for threshold in (F(1),F(3,2),F(2),F(3),F(4)):
        words=stop_words(t,threshold,threshold==1)
        if not words:continue
        modulus=3**(1+max(sum(w) for w,_ in words))
        actual=set()
        expected_count=F(0)
        tilt_mass=F(0)
        for w,g in words:
            residues,m=legal_rows(w)
            for r in residues: actual.update(range(r,modulus,m))
            p=F(1,3**sum(w))
            expected_count+=p
            tilt_mass+=p*g*g
        true_mass=F(len(actual),2*modulus//3)
        assert tilt_mass<=1 and true_mass<=expected_count
        if threshold==1:assert expected_count<=F(7,12)
        else:assert expected_count*threshold**2<=1
        print(f'ternary t={t} threshold={threshold} stopped={len(words)} actual_mass={true_mass}')


def test_shield(y,t):
    assert t*2**t<=2*y
    true_safe=slope_safe=0
    for m in range(y+1,2*y+1):
        if m%3==0:continue
        todo=[(m,0,1)]
        hit_low=hit_gain=False
        while todo:
            n,l,p=todo.pop()
            hit_low|=n<m
            hit_gain|=p>2**l
            if l<t:
                todo.append((2*n,l+1,p))
                if n%9 in (2,8):todo.append(((2*n-1)//3,l+1,3*p))
        assert not hit_low or hit_gain
        slope_safe+=not hit_gain
        true_safe+=not hit_low
    print(f'physical octave=({y},{2*y}] reverse_t={t} no_gain={slope_safe} no_smaller={true_safe}')


def first_exits(y,eps):
    xs=range(1,y+1)
    floor=set()
    cut=set()
    for n in xs:
        if n%3==0:continue
        now=n
        q=t=0
        seen=set()
        while now<=y and now not in seen:
            seen.add(now)
            q+=now%2
            t+=1
            now=tmap(now)
        if now<=y:continue
        assert y<now<=(3*y+1)//2 and t<=y
        power=eps.denominator
        if 3**(q*power)>=2**(t*power)*now**(power-eps.numerator):
            floor.add(now)
            assert n**power<=now**eps.numerator
            if n**power<=((3*y+1)//2)**eps.numerator:cut.add(now)
    assert floor==cut
    return sorted(floor)


if __name__=='__main__':
    count,positive=physical_tables(1500)
    print(f'literal finite persistent prefixes={count}, edges with strictly positive local defect={positive}')
    test_ternary(12)
    for y,t in [(128,5),(512,7),(2048,8)]:test_shield(y,t)
    for y in (100,1000,5000):
        for e in (F(1,3),F(1,2),F(2,3)):
            exits=first_exits(y,e)
            print(f'Y={y} eps={e} high-gain first exits={len(exits)} first={exits[:3]}')
