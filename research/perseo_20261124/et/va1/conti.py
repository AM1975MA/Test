import core as C
from core import *
def rules(a):
    b=a.Bhat.to_numpy();k=a.beneficioKhat.fillna(0).to_numpy()
    def act(when,r='B'):return np.where(when,r,'Z')
    return dict(Z=act(b!=b),netto=act(b<0),indice=act(b==b),media=act(a.Bref<0),prudente=act((b<0)&(a.PBhat<.5)),trasferito=act(a.That<0),lordo=act(a.Bghat<0),numero=act(k<0,'K'),tre=np.array(['Z','B','K'])[np.argmin([b*0,b,k],axis=0)])
def case(g):
    m=C.m;tag=key(m,g)
    a=xs[m,g];sig=rules(a);ids,w,q,run=C.book(g);plans,K=C.targets(g,ids,w)
    z=read_np(D/'conti'/f'{tag}.npz');mo=C.mo[24:];fx=C.fx;start=mo[0]
    meta=[];monthly=[];archive={};qc={}
    for sc in tc.S:
        cache={};base=z[sc+'Z'];peak=z['c1Z'][mo[1:]]/z['c1Z'][mo[:-1]]>=1.10
        for pol,r in sig.items():
            token=r.tobytes()
            if token not in cache:
                if pol=='Z':
                    v=base;o=z[sc+'Z_o'];y=v*fx;y[0]=C.cap
                else:
                    y,o=run(sc,C.combine(plans,r,mo));v=y/fx
                    np.testing.assert_array_equal(v[:start+1],base[:start+1])
                err,mc,book=tc.audit(C.e,o,0,y,sc,C.cap)
                cache[token]=(v,o,err,mc,book,pol)
                archive[sc+pol]=v;archive[sc+pol+'_o']=o
            v,o,err,mc,book,name=cache[token]
            qc[sc+pol]=sc+name
            tr=o[o['day']>=start];days=tr['day'];fee=tr['fee']/fx[days]
            ix=np.searchsorted(mo,days,side='right')-1
            count=np.bincount(ix,minlength=58);paid=np.bincount(ix,weights=fee,minlength=58)
            assert len(count)==58
            ret=100*(v[mo[1:]]/v[mo[:-1]]-1);zz=100*(base[mo[1:]]/base[mo[:-1]]-1)
            diff=1e4*np.diff(np.log(v[mo]/base[mo]))
            assert abs(diff.sum()-1.e4*np.log(v[-1]/base[-1]))<1e-7
            aa=age(v)
            meta.append(dict(area=m,gruppo=g,sc=sc,metodo=pol,B=(r=='B').sum(),K=(r=='K').sum(),partenza=v[start],saldo=v[-1],extra_euro=v[-1]-base[-1],rel=100*(v[-1]/base[-1]-1),dd=dd(v[start:]),attesa=aa[start:].max(),vol=100*np.diff(np.log(v[start:])).std(ddof=1)*np.sqrt(252),ordini=len(tr),costi=fee.sum(),err=err,cassa=mc,senza3=100*np.expm1(np.sort(diff)[:-3].sum()*1e-4),picchi=peak.sum(),inferiori=(diff[peak]<-1e-8).sum(),saldo24=v[mo[36]],extra24=v[mo[36]]-base[mo[36]]))
            monthly.append(pd.DataFrame(dict(area=m,gruppo=g,sc=sc,metodo=pol,mese=a.mese.to_numpy(),j=a.j.to_numpy(),azione=r,stallo=a.stallo.to_numpy(),picco=peak,r=ret,z=zz,pb=diff,ordini=count,costi=paid,saldo=v[mo[1:]],base=base[mo[1:]])))
    np.savez_compressed(U/'paths'/f'{tag}.npz',**archive,alias=json.dumps(qc))
    return meta,pd.concat(monthly,ignore_index=True)
def groups(x):
    rows=[]
    for (m,sc,p),a in x.groupby(['area','sc','metodo']):
        for per,ok in {'tutto':a.j>=24,'2022-24':a.j<60,'2025-26':a.j>=60,'2022-23':a.j<48}.items():
            for n,flag in {'tutti':ok,'stallo':a.stallo==1,'ordinari':~a.picco,'picchi':a.picco}.items():
                b=a[ok&flag];r=compound(b.r);z=compound(b.z)
                rows.append(dict(area=m,sc=sc,metodo=p,periodo=per,fase=n,n=len(b),r=r,z=z,extra_pp=r-z,rel=100*np.expm1(b.pb.sum()*1.e-4),inferiori=(b.pb< -1.e-8).sum(),superiori=(b.pb>1.e-8).sum(),cambi=(b.azione!='Z').sum(),costi=b.costi.sum(),ordini=b.ordini.sum()))
    return pd.DataFrame(rows)
def main():
    global xs
    xs={k:a.sort_values('j') for k,a in pd.read_parquet(U/'stime.parquet').groupby(['area','gruppo'])}
    rows=[];mm=[];start=time.time()
    for m in AREAS:
        C.environment(m)
        for t,x in poolrun(case,G,6):rows+=t;mm.append(x)
        print(m,round(time.time()-start,1),flush=True)
    s=pd.DataFrame(rows);x=pd.concat(mm,ignore_index=True)
    assert len(s)==3348 and len(x)==3348*58
    s.to_parquet(U/'conti.parquet',index=False);x.to_parquet(U/'mensili.parquet',index=False)
    print(s[['err','cassa']].agg(['min','max']))
    f=s[s.gruppo=='FULL'];table(f,'saldi')
    q=table(groups(x[x.gruppo=='FULL']),'fasi')
    print(f[f.metodo=='netto'][['area','sc','B','rel','extra_euro','extra24','inferiori','senza3']].round(2).to_string(index=False))
    print(q.query('sc=="c1" and metodo=="netto" and periodo=="2022-24"').round(3).to_string(index=False))
if __name__=='__main__':main()
