import core as C
from core import *
def rotate(n):
    r=np.roll(choices,n);plan=C.combine(plans,r,C.mo[24:]);pair=[]
    for sc in ('c1','c2'):
        y,o=run(sc,plan)
        err,mc,_=tc.audit(C.e,o,0,y,sc,C.cap)
        rel=100*(y[-1]/C.fx[-1]/ref[sc+'Z'][-1]-1)
        if n==0:np.testing.assert_array_equal(y/C.fx,ref[sc+'netto'])
        pair.append(dict(area=C.m,sc=sc,shift=n,rel=rel,ordini=len(o),errore=err))
    return pair
def timing(x):
    global choices,run,plans,ref
    xx=[]
    for m in AREAS:
        C.environment(m);ids,w,q,run=C.book('FULL');plans,k=C.targets('FULL',ids,w)
        choices=x[(x.area==m)&(x.sc=='c1')&(x.metodo=='netto')].sort_values('j').azione.to_numpy()
        ref=read_np(U/'paths'/f'{m}_FULL.npz')
        for v in poolrun(rotate,list(range(58)),6):xx+=v
    a=table(xx,'ruotati',True)
    h=[]
    for (m,sc),b in a.groupby(['area','sc']):
        v=b.rel.to_numpy()
        h.append(dict(area=m,sc=sc,effettivo=v[0],mediana=np.median(v[1:]),almeno_pari=(v[1:]>=v[0]-1.e-10).sum(),n=len(v)-1,migliore=v.max(),peggiore=v.min()))
    print(table(h,'calendari').round(3))
def bands(series,names,group):
    # Un solo calendario sincrono per ogni famiglia. Bande centrate con deviazione bootstrap per singola serie.
    A=np.stack(series,axis=1);N=len(A);b=A.mean(0);v=[]
    for L in (3,6,12):
        src=np.random.default_rng(20270101+L).integers(0,N,size=(4999,int(np.ceil(N/L))))
        i=((src[:,:,None]+np.arange(L))%N).reshape(len(src),-1)[:,:N]
        mat=np.zeros((len(i),N),int);np.add.at(mat,(np.arange(len(i))[:,None],i),1)
        d=mat@A/N-b;sd=d.std(0,ddof=1);active=sd>1.e-12
        z=np.abs(d[:,active]/sd[active]);q=np.quantile(z.max(axis=1),.95)
        for k,r in enumerate(names):
            lo,hi=np.quantile(d[:,k]+b[k],[.025,.975])
            v.append(dict(**r,famiglia=group,blocco=L,n=N,stima=b[k],bassa=b[k]-q*sd[k],alta=b[k]+q*sd[k],puntuale_inf=lo,puntuale_sup=hi))
    return v
def bootstrap(x,q):
    names=[];series=[]
    for (m,s,p),a in x[x.metodo!='Z'].groupby(['area','sc','metodo']):
        names.append(dict(area=m,sc=s,misura=p));series.append(a.sort_values('j').pb.to_numpy())
    out=bands(series,names,'conto_pb')
    for fam,cols in [('previsioni',['B','T','PB','PT']),('rango',['IC','IC-meno-placebo','Rpb']),('vantaggio',['B','Bg','beneficioK','B-meno-Bg'])]:
        keys=[];data=[]
        for m,a in q.groupby('area'):
            a=a.sort_values('j')
            if fam!='rango':a=a.dropna(subset=['B'])
            for k in cols:
                if fam=='previsioni':
                    v=(a[k]-a[k+'ref'])**2-(a[k]-a[k+'hat'])**2
                elif '-meno-' in k:
                    p,r=k.split('-meno-');v=a[p]-a[r]
                else:v=a[k]
                assert np.isfinite(v).all()
                data.append(v.to_numpy());keys.append(dict(area=m,sc='media' if fam!='rango' else 'c1',misura=k))
        out+=bands(data,keys,fam)
    z=table(out,'bande')
    print(z[(z.blocco==6)&(z.misura.isin(['B','PB','netto','IC','Rpb']))][['area','sc','famiglia','misura','stima','bassa','alta']].round(4).to_string(index=False))
def transfer(s,x):
    rows=[]
    for (m,p),a in s.groupby(['area','metodo']):
        r=a.pivot(index='gruppo',columns='sc',values='rel');f=a.pivot(index='gruppo',columns='sc',values='senza3')
        flag=(r[['c1','c2']]>1.e-8).all(axis=1)
        z=x[(x.area==m)&(x.metodo==p)&(x.j<60)]
        ordinary=z[~z.picco].groupby(['gruppo','sc']).pb.sum().unstack()
        stallo=z[z.stallo==1].groupby(['gruppo','sc']).pb.sum().unstack()
        pic=a.pivot(index='gruppo',columns='sc',values='inferiori')
        rows.append(dict(area=m,metodo=p,n=len(r),c1=(r.c1>1e-8).sum(),c2=(r.c2>1e-8).sum(),mediana1=r.c1.median(),mediana2=r.c2.median(),insieme=flag.sum(),coppie=flag.groupby(flag.index.str[:2]).all().sum(),stress=(r>1e-8).all(axis=1).sum(),senza3=(f[['c1','c2']]>1e-8).all(axis=1).sum(),ordinari=(ordinary[['c1','c2']]>1e-8).all(axis=1).sum(),stallo=(stallo[['c1','c2']]>1e-8).all(axis=1).sum(),anche_picchi=(flag&(pic[['c1','c2']]==0).all(axis=1)).sum(),inattivi=(a[a.sc=='c1'].B+a[a.sc=='c1'].K==0).sum()))
    v=table(rows,'panieri')
    print(v[v.metodo=='netto'].round(3).to_string(index=False))
def cond(q):
    rows=[]
    for m,a in q.dropna(subset=['B']).groupby('area'):
        for name,f in {'tutti':a,'svantaggio':a[a.Bhat<0],'vantaggio':a[a.Bhat>=0],'stallo':a[a.stallo==1],'2022-24':a[a.j<60],'2025-26':a[a.j>=60],'alto':a[a.Bhat>=a.Bref],'basso':a[a.Bhat<a.Bref]}.items():
            rows.append(dict(area=m,gruppo=name,n=len(f),previsto=f.Bhat.mean(),netto=f.B.mean(),lordo=f.Bg.mean(),attrito=(f.B-f.Bg).mean(),prob=f.PBhat.mean(),frequenza=f.PB.mean(),c1=f.c1Bpb.mean(),c2=f.c2Bpb.mean(),positivi=(f.B>0).sum(),positivi_due=((f.c1Bpb>0)&(f.c2Bpb>0)).sum(),negativi_due=((f.c1Bpb<0)&(f.c2Bpb<0)).sum(),divergenza=(f.c1Bpb*f.c2Bpb<0).sum(),mediana=f.B.median()))
    print(table(rows,'condizioni').query('gruppo=="svantaggio"').round(3).to_string(index=False))
def main():
    s=pd.read_parquet(U/'conti.parquet');x=pd.read_parquet(U/'mensili.parquet');q=pd.read_parquet(U/'stime.parquet').query('gruppo=="FULL"')
    transfer(s.query('gruppo!="FULL"'),x.query('gruppo!="FULL"'))
    x=x[x.gruppo=='FULL']
    cond(q);bootstrap(x,q);timing(x)
if __name__=='__main__':main()
