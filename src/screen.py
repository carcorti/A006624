"""Small structural diagnostic for A006624, weights 97 and 103. Python 3.10+."""
from itertools import combinations, permutations

def cores(weights):
    # Split each block of identical columns into zeros followed by ones.
    perms = [p for p in permutations(range(len(weights)))
             if tuple(weights[i] for i in p) == weights]
    def visit(rows, blocks):
        k = len(rows)
        if k == len(weights):
            def key(p):
                return sorted(tuple((rows[i] >> j) & 1 for i in p) for j in range(17))
            if key(perms[0]) == min(map(key, perms)):
                yield rows
            return
        def split(j, left, bits, parts):
            if j == len(blocks):
                if left == 0:
                    yield from visit(rows + (bits,), parts)
                return
            a,b = blocks[j]
            for t in range(max(0,left-(17-b)), min(left,b-a)+1):
                c = b-t
                r = bits | (((1<<t)-1)<<c)
                if all((r & x).bit_count() <= 3 for x in rows):
                    yield from split(j+1,left-t,r,parts+[(u,v) for u,v in [(a,c),(c,b)] if u<v])
        yield from split(0,weights[k],0,[])
    yield from visit((),[(0,17)])

def probe(pool, target):
    # Greedy coloring bounds each prefix. Stop at a fixed node limit.
    adj = [sum(1<<j for j,y in enumerate(pool) if (x&y).bit_count()<=3) for x in pool]
    calls = 0
    def visit(mask, need):
        nonlocal calls
        calls += 1
        if calls > 50000:
            raise TimeoutError
        order = []
        uncolored = mask
        color = 0
        while uncolored:
            color += 1
            rest = uncolored
            while rest:
                bit = rest & -rest
                i = bit.bit_length()-1
                order.append((bit,i,color))
                uncolored ^= bit
                rest = rest & ~bit & ~adj[i]
        for bit,i,bound in reversed(order):
            if bound < need:
                break
            mask ^= bit
            if need==1 or visit(mask & adj[i],need-1):
                return True
        return False
    try:
        return visit((1<<len(pool))-1,target), calls
    except TimeoutError:
        return 'limit', calls

def main():
    pool = [sum(1<<j for j in s) for s in combinations(range(17),7)]
    for n,w,count in [(13,(9,9,8,8),2),(13,(8,)*6,4),(14,(9,9,8),1),
                      (14,(9,8,8,8),10),(14,(8,)*5,10)]:
        sizes=[]
        for rows in cores(w):
            candidates = [y for y in pool if all((x&y).bit_count()<=3 for x in rows)]
            result, calls = probe(candidates,n-len(rows))
            if result is not False:
                raise ValueError((w,rows,result,calls))
            sizes.append(len(candidates))
        if len(sizes)!=count:
            raise ValueError(w)
        print(n,w,count,sorted(sizes))
if __name__ == '__main__':
    main()
