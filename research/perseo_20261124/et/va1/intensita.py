import core as C
from core import *
def split(a):
    rows=[]
    for (m,g),b in a.groupby(['area','gruppo']):
        for per,r in [('tutto',b),('2022-24',b[b.j<60]),('2025-26',b[b.j>=60])]:
            hi=r.Bhat>=r.Bref
            low=r[~hi];high=r[hi]
            row=dict(area=m,gruppo=g,periodo=per,alti=len(high),bassi=len(low))
            for k in ('B','c1Bpb','c2Bpb','PB','Bhat'):
                row[k+'_alto']=high[k].mean();row[k+'_basso']=low[k].mean();row[k+'_diff']=high[k].mean()-low[k].mean()
            rows.append(row)
    u=table(rows,'intensita',True)
    print(table(u[u.gruppo=='FULL'],'intensita')[['area','periodo','alti','bassi','B_alto','B_basso','c1Bpb_diff','c2Bpb_diff']].round(1).to_string(index=False))
    t=u[u.gruppo!='FULL'].copy()
    t['entrambe']=(t.c1Bpb_diff>0)&(t.c2Bpb_diff>0)
    t['sopra']=t.B_diff>0
    d=t.groupby(['area','periodo']).agg(n=('B_diff','count'),sopra=('sopra','sum'),entrambe=('entrambe','sum'),mediana=('B_diff','median')).reset_index()
    print(table(d,'intensita_meta').round(2).to_string(index=False))
def bands(a):
    b=a[a.gruppo=='FULL']
    r=[]
    for L in (3,6,12):
        src=np.random.default_rng(20270101+L).integers(0,57,size=(4999,int(np.ceil(57/L))))
        ix=((src[:,:,None]+np.arange(L))%57).reshape(len(src),-1)[:,:57]
        ix=np.vstack([np.arange(57),ix])
        z=[];keys=[]
        for m,v in b.groupby('area'):
            v=v.sort_values('j');u=(v.Bhat>=v.Bref).to_numpy()[ix]
            for k in ('B','c1Bpb','c2Bpb'):
                y=v[k].to_numpy()[ix]
                with np.errstate(divide='ignore',invalid='ignore'):
                    z.append((y*u).sum(1)/u.sum(1)-(y*~u).sum(1)/(~u).sum(1))
                keys.append((m,k))
        x=np.array(z).T;x=x[np.isfinite(x).all(1)]
        sd=x[1:].std(0,ddof=1);q=np.quantile(np.abs((x[1:]-x[0])/sd).max(axis=1),.95)
        for k,(m,name) in enumerate(keys):
            r.append(dict(area=m,misura=name,blocco=L,n=len(x)-1,diff=x[0,k],inf=x[0,k]-q*sd[k],sup=x[0,k]+q*sd[k]))
    print(table(r,'intensita_bande').query('blocco==6 and misura=="B"').round(1))
def mix(g):
    m=C.m;tag=key(m,g);ids,w,q,run=C.book(g)
    a=xs[m,g];h=a.Bhat.to_numpy();r=a.Bref.to_numpy()
    f=np.clip(np.divide(h,r,out=(h>=0).astype(float),where=r>0),0,1)
    months=C.mo[24:];schedule=[None]*len(C.d)
    for lo,hi,s in zip(months[:-1],months[1:],f):
        if s==1:continue
        for t in range(lo-1,hi-1):
            old={}
            for j,x in zip(ids[t],w[t]):
                if j<len(C.names) and x>0:old[int(j)]=old.get(int(j),0.)+x
            mass=sum(old.values())
            if not mass:continue
            u={j:p/mass*s for j,p in old.items() if s>0}
            u[C.ind]=u.get(C.ind,0.)+1-s
            assert abs(sum(u.values())-1)<1e-10
            schedule[t]=list(u.items())
    z=read_np(D/'conti'/f'{tag}.npz');pk=z['c1Z'][months[1:]]/z['c1Z'][months[:-1]]>=1.10
    arc={};rows=[];mon=[]
    for sc in tc.S:
        y,o=run(sc,schedule);v=y/C.fx
        err,mc,_=tc.audit(C.e,o,0,y,sc,C.cap)
        arc[sc]=v;arc[sc+'_o']=o
        base=z[sc+'Z'];np.testing.assert_array_equal(v[:months[0]+1],base[:months[0]+1])
        diff=1e4*np.diff(np.log(v[months]/base[months]))
        oz=z[sc+'Z_o']
        def trades(o):
            s=o[o['day']>=months[0]];return len(s),sum(s['fee']/C.fx[s['day']])
        n,fee=trades(o);nz,feez=trades(oz)
        primary=com.loc[(m,g,sc)]
        rows.append(dict(area=m,gruppo=g,sc=sc,quota=f.mean(),integrali=(f==0).sum(),parziali=((f>0)&(f<1)).sum(),saldo=v[-1],extra_euro=v[-1]-base[-1],rel=100*(v[-1]/base[-1]-1),su_netto=100*(v[-1]/primary-1),ordini=n,costi=fee,delta_costi=fee-feez,delta_ordini=n-nz,ordinari24=100*np.expm1(diff[:36][~pk[:36]].sum()/1.e4),inferiori=(diff[pk]< -1e-8).sum(),senza3=100*np.expm1(np.sort(diff)[:-3].sum()/1.e4),dd=dd(v[months[0]:]),errore=err,cassa=mc))
        mon.append(pd.DataFrame(dict(area=m,gruppo=g,sc=sc,mese=a.mese.to_numpy(),quota=f,picco=pk,pb=diff,saldo=v[months[1:]])))
    np.savez_compressed(U/'mix'/f'{tag}.npz',**arc)
    return rows,pd.concat(mon,ignore_index=True)
def main():
    global xs,com
    (U/'mix').mkdir(exist_ok=True)
    a=pd.read_parquet(U/'stime.parquet')
    xs={k:z.sort_values('j') for k,z in a.groupby(['area','gruppo'])}
    com=pd.read_parquet(U/'conti.parquet').query('metodo=="netto"').set_index(['area','gruppo','sc']).saldo
    rows=[];mm=[]
    for m in AREAS:
        C.environment(m)
        for r,v in poolrun(mix,G,6):rows+=r;mm.append(v)
    pd.concat(mm,ignore_index=True).to_parquet(U/'graduale.parquet',index=False)
    s=table(rows,'graduale',True)
    print(table(s[s.gruppo=='FULL'],'graduale')[['area','sc','quota','parziali','rel','su_netto','delta_costi','delta_ordini','ordinari24','inferiori','senza3']].round(2).to_string(index=False))
    v=[]
    for m,h in s[s.gruppo!='FULL'].groupby('area'):
        b=h.pivot(index='gruppo',columns='sc',values=['rel','su_netto','ordinari24','senza3','inferiori'])
        keys=['c1','c2']
        v.append(dict(area=m,**{k:(b[k][keys]>1.e-8).all(axis=1).sum() for k in ('rel','su_netto','ordinari24','senza3')},stress=(b.rel>1.e-8).all(axis=1).sum(),anche_picchi=((b.rel[keys]>1.e-8)&(b.inferiori[keys]==0)).all(axis=1).sum()))
    print(table(v,'graduale_meta'))
    a=a.dropna(subset=['B']);split(a);bands(a)
if __name__=='__main__':main()
