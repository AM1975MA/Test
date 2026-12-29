"""F16. Richieste limitate ex ante, costi per quota comprensivi del limite di prezzo."""
from math import floor
def spesa(req,qty,fee):
    return sum(fee+n*req[j][1] for j,n in qty.items() if n)
def insieme(req,cash,fee):
    if not req:return {}
    if spesa(req,{j:u for j,(u,c) in req.items()},fee)<=cash:return {j:u for j,(u,c) in req.items()}
    # Un passo < 1 / max(u)^2 separa anche due rapporti consecutivi.
    den=2*max(int(u) for u,c in req.values())**2
    def minimo(t):
        return {j:(t*int(u)+den-1)//den for j,(u,c) in req.items()} if t else {}
    lo=0;hi=den
    while lo+1<hi:
        mid=(lo+hi)//2
        if spesa(req,minimo(mid),fee)<=cash:lo=mid
        else:hi=mid
    out=minimo(lo)
    assert spesa(req,out,fee)<=cash<spesa(req,minimo(hi),fee)
    # Secondo obiettivo euristico. Residuo di valore più elevato, id in parità.
    while True:
        free=cash-spesa(req,out,fee)
        cand=[j for j,(u,c) in req.items() if out.get(j,0)<u and c+fee*(j not in out)<=free]
        if not cand:break
        j=max(cand,key=lambda j:((req[j][0]-out.get(j,0))*req[j][1],-j))
        out[j]=out.get(j,0)+1
    return out
def classico(req,cash,fee):
    if not req:return {}
    fac=min(1.,max(0.,(cash-fee*len(req))/sum(u*c for u,c in req.values())))
    out={}
    for j,(u,c) in req.items():
        n=floor(u*fac)
        if n:cash-=fee+n*c;out[j]=n
    if fac<1.:
        for j in sorted(req,key=lambda j:(-(req[j][0]*fac-out.get(j,0)),j)):
            u,c=req[j];extra=c+fee*(j not in out)
            if out.get(j,0)<u and extra<=cash:out[j]=out.get(j,0)+1;cash-=extra
    return out
def compra(req,cash,fee,flag,bm,cap):
    solver=insieme if flag&2 else classico
    if not flag&1:return solver(req,cash,fee)
    assert 0<=cap<=cash
    q={}
    for index,fund in [(True,cap),(False,cash-cap)]:
        rr={j:v for j,v in req.items() if (j==bm)==index}
        sub=solver(rr,fund,fee)
        assert spesa(rr,sub,fee)<=fund+1e-7
        q.update(sub)
    return q
if __name__=='__main__':
    from itertools import product
    import random
    r=random.Random(1616)
    for it in range(5000):
        req={j:(r.randint(1,8),r.randint(1,100)) for j in range(1+it%3)}
        cash=r.randrange(1400);fee=it%3
        def frac(q):return min(q.get(j,0)/req[j][0] for j in req)
        def feasible():
            for vals in product(*(range(n+1) for n,_ in req.values())):
                q=dict(enumerate(vals))
                if spesa(req,q,fee)<=cash:yield frac(q)
        out=insieme(req,cash,fee)
        assert frac(out)==max(feasible())
        for flag in range(4):
            q=compra(req,cash,fee,flag,0,cash*r.random())
            assert spesa(req,q,fee)<=cash+1e-8 and all(0<u<=req[j][0] for j,u in q.items())
    print('5000 problemi confrontati con enumerazione, 20000 allocazioni controllate, zero errori')
