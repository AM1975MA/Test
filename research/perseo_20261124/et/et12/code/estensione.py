from motore12 import *
import copy
@lru_cache(maxsize=6)
def paths(v,m,phase):
    u=copy.copy(prepare(v,m))
    n=u.n;idx=np.arange(n)
    change=np.r_[True,(np.diff(np.sort(u.ids,axis=1),axis=0)!=0).any(1)]
    u.review=np.where(idx<u.c.start,u.review,change|(idx%5==phase))
    std=trail(u);con=trail(u,True)
    base=target(u,std.visible)
    alt=target(u,con.visible&con.state,residual='Limitata')
    alt[:u.c.start]=base[:u.c.start]
    if phase==0:assert np.max(abs(base-u.c.tape))<1.e-10
    return base,alt
def segments(a):
    s=np.flatnonzero(a & ~np.r_[False,a[:-1]])
    e=np.flatnonzero(a & ~np.r_[a[1:],False])+1
    return list(zip(s,e))
def task(key):
    v,m,r,sc,p=key
    b,a=paths(v,m,p)
    x=scenario(v,m,r,sc,custom=b);y=scenario(v,m,r,sc,custom=a)
    d=x.c.days;g=metrics(x);h=metrics(y)
    tag=dict(version=v,market=m,reference=r,scenario=sc,phase=p)
    results=dict(**tag,**h,**{'diff_'+k:h[k]-g[k] for k in ['cagr','mdd','worst1','worst5','es5','orders','stops','exposure','annual_cost']},base_cagr=g['cagr'])
    omit=[];books=[];orders=[]
    discord=(np.max(abs(a-b),axis=1)>1.e-10)
    results.update(days_changed=discord[x.c.start:-1].sum(),blocks=len(segments(discord)))
    for code,obj in [('confronto',x),('combinata',y)]:
        books.append(pd.DataFrame(dict(date=d,nav=obj.nav,cash=obj.a['cash'],code=code,**tag)))
        orders.append(obj.f.assign(code=code,**tag))
    if v=='D2' and sc=='base' and p==0:
        for i,j in segments(discord):
            temp=a.copy();temp[i:j]=b[i:j]
            z=scenario(v,m,r,sc,custom=temp)
            assert np.max(abs(y.nav[:i+1]-z.nav[:i+1]))<1.e-7
            t=metrics(z)
            omit.append(dict(**tag,start=d[i],end=d[j] if j<len(d) else None,n=j-i,original=h['cagr']-g['cagr'],
                            remainder=t['cagr']-g['cagr'],effect=h['cagr']-t['cagr'],mdd=t['mdd'],error=z.err))
    return results,books,orders,omit
def main():
    jobs=list(product(['D2'],MARKETS,['UNICA','F8'],CASES,range(5)))+list(product(['storico','severo'],MARKETS,['UNICA','F8'],CASES,[0]))
    with ProcessPoolExecutor(max_workers=6) as pool:
        out=list(pool.map(task,jobs,chunksize=5))
    save(pd.DataFrame([x[0] for x in out]),'fasi.csv')
    save(pd.concat(sum([x[1] for x in out],[])),'serie_fasi.csv.gz')
    save(pd.concat(sum([x[2] for x in out],[])),'ordini_fasi.csv.gz')
    save(pd.DataFrame(sum([x[3] for x in out],[])),'omissioni.csv')
    print(len(out),'coppie')
if __name__=='__main__':main()
