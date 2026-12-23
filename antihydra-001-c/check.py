"""ANTIHYDRA-001-C finite checks of the lemmas. Not a search; well under a second."""
def T(a): return (3*a)//2
def g(a): return 2 if a%2==0 else -1
def v2(x):
    r=0
    while x%2==0: x//=2; r+=1
    return r
N=3000
a=[8]
for _ in range(N): a.append(T(a[-1]))
b=[0]
for n in range(N): b.append(b[-1]+g(a[n]))
E=[sum(1 for j in range(n) if a[j]%2==0) for n in range(0,N+1,250)]
print("L1 b_n = 3E_n - n holds at n=0,250,...,3000:", all(b[n]==3*e-n for n,e in zip(range(0,N+1,250),E)))
print("L2 eps_n = [a_{n+1} = 1 mod 3], a_{n+1} never 2 mod 3, n<3000:", all((a[n]%2==1)==(a[n+1]%3==1) and a[n+1]%3!=2 for n in range(N)))
print("L2 for every a in [1,20000]:", all(((T(x)%3==1)==(x%2==1)) and T(x)%3!=2 for x in range(1,20001)))
print("L3 T injective and inverse is ceil(2y/3) on y != 2 mod 3, y<30000:", all(T(-(-2*y//3))==y for y in range(1,30000) if y%3!=2) and len({T(x) for x in range(1,20000)})==19999)
print("    8 mod 3 =",8%3,"(8 is the root of its chain)")
def U(y): return (2*y+y%3)//3
for k in range(1,10):
    words={}
    for y in range(3**k):
        w=[];z=y;ok=True
        for _ in range(k):
            if z%3==2: ok=False;break
            w.append(z%3); z=U(z)
        if ok: words.setdefault(tuple(w),[]).append(y)
    assert len(words)==2**k and all(len(v)==1 for v in words.values())
print("L4 residues mod 3^k with k backward steps <-> parity words: bijection, 2^k residues, k=1..9: True")
ok=True
for n in range(9,N,37):
    k=9; y=a[n]%3**k; s=0
    for _ in range(k): s += (-1 if y%3==1 else 2); y=U(y)
    ok &= (s==b[n]-b[n-k])
print("L4 consequence b_n - b_{n-9} = W_9(a_n mod 3^9) on the orbit:", ok)
print("T6 witnesses: T(6)=%d, v2(9-1)=%d | T(7)=%d, v2(10)=%d"%(T(6),v2(T(6)-1),T(7),v2(T(7))))
for K in (3,5,8):
    c=(2*pow(3,-1,2**K))%2**K; ok=True
    for s in range(K+1,K+12):
        m=pow(3,-1,2**(s+1)); m = m if v2(3*m-1)==s else m+2**s
        e=2*m+2**(s+5)*7
        ok &= (e%2**K==c and v2(e)==1 and v2(T(e)-1)==s)
    print("T6 K=%d: one fixed state (v2=1, a = %d mod 2^%d) leads to odd runs of every length s=K+1..K+11:"%(K,c,K), ok)
blocks=[];n=0;x=8;B=0
while n<N:
    if x%2: s=v2(x-1); blocks.append(('o',s,B)); 
    else: s=v2(x); blocks.append(('e',s,B))
    for _ in range(s): B+=g(x); x=T(x); n+=1
pairs=[(blocks[i][1],blocks[i+1][1]) for i in range(len(blocks)-1) if blocks[i][0]=='e']
viol=[p for p in pairs if p[1]>2*p[0]]
print("C1 one-block lookahead needs s_next <= 2r: %d of %d even blocks violate; first (r,s) = %s"%(len(viol),len(pairs),viol[0] if viol else None))
odd=[(s,B) for t,s,B in blocks if t=='o']
print("orbit prefix: %d odd blocks, max odd run %d, min slack B-s %d"%(len(odd),max(s for s,_ in odd),min(B-s for s,B in odd)))
