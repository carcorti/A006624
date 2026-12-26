"""Independent finite check using column multiplicities and increasing subsets."""
from itertools import combinations as choose, combinations_with_replacement as multisets, permutations
from collections import Counter
from pathlib import Path

def check(ok):
    if not ok:
        raise ValueError('check failed')

def test_matrix():
    lines = Path(__file__).with_name('w102.txt').read_text().splitlines()
    check(len(lines)==14 and all(len(s)==17 and set(s)<=set('01') for s in lines))
    check(sum(s.count('1') for s in lines)==102)
    for four in choose(range(17),4):
        check(sum(all(s[j]=='1' for j in four) for s in lines)<=1)
    print('102 verified on 2380 sets of four columns')

def patterns(w):
    # For 3,4 heavy rows use tangent h-1, for 5 use 2h-3.
    m=len(w)
    I=range(m)
    pairs=list(choose(I,2))
    t=2 if m==5 else 1
    slack=3*len(pairs)-t*sum(w)+17*t*(t+1)//2
    # For five rows triples cost zero. See the note for the range
    # of five through seven high columns. All other cases pay >=1 per high column.
    types=[s for k in range(3,m+1) if (k-t)*(k-t-1)//2<=slack for s in choose(I,k)]
    for count in (range(5,8) if m==5 else range(slack+1)):
        for high in multisets(types,count):
            budget=slack-sum((len(s)-t)*(len(s)-t-1)//2 for s in high)
            if budget<0: continue
            for d in range(budget+1):
                for losses in multisets(pairs,d):
                    cols=list(high)
                    for p in pairs:
                        n=3-losses.count(p)-sum(set(p)<=set(s) for s in high)
                        if n<0: break
                        cols.extend([p]*n)
                    else:
                        for i in I:
                            n=w[i]-sum(i in s for s in cols)
                            if n<0: break
                            cols.extend([(i,)]*n)
                        else:
                            if len(cols)<=17:
                                yield cols+[()]*(17-len(cols))

def extend(cols,w,universe,n):
    heavy=[{j for j,s in enumerate(cols) if i in s} for i in range(len(w))]
    check(list(map(len,heavy))==list(w) and all(len(a&b)<4 for a,b in choose(heavy,2)))
    pool=[s for s in universe if all(len(s & row)<4 for row in heavy)]
    later=[sum(2**j for j in range(i) if len(s & pool[j])<4) for i,s in enumerate(pool)]
    def exists(options,left):
        while options.bit_count()>=left:
            i=options.bit_length()-1
            if left==1 or exists(options & later[i],left-1):
                return True
            options-=2**i
        return False
    check(not exists(2**len(pool)-1,n-len(w)))
    return len(pool)

if __name__=='__main__':
    test_matrix()
    universe=list(map(set,choose(range(17),7)))
    for n,w,count in [(13,(9,9,8,8),2),(14,(9,9,8),1),(14,(9,8,8,8),10),(14,(8,)*5,10)]:
        extra=[]
        # Permute the labels of each retained multiset to mark all equivalent ones.
        seen=set()
        sizes=[]
        for cols in patterns(w):
            if tuple(sorted(cols)) in seen: continue
            sizes.append(extend(cols,w,universe,n))
            if len(w)==5:
                # Try every labelled sixth heavy row before testing seven light rows.
                H=[{j for j,s in enumerate(cols) if i in s} for i in range(5)]
                for row in choose(range(17),8):
                    if all(len(set(row)&x)<=3 for x in H):
                        new=[s+(5,) if j in row else s for j,s in enumerate(cols)]
                        extra.append(extend(new,w+(8,),universe,13))
            for p in permutations(range(len(w))):
                if tuple(w[i] for i in p)==w:
                    seen.add(tuple(sorted(tuple(sorted(p[i] for i in s)) for s in cols)))
        check(len(sizes)==count)
        if len(w)==5:
            check(bool(extra))
            print('six eights',len(extra),Counter(extra))
        print(w,len(seen),len(sizes),sorted(sizes),flush=True)
