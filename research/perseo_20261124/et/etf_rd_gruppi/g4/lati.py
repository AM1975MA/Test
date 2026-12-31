"""G4B. Due lati, famiglia, verifica delle ancore. Conta solo i movimenti simulati."""
from motore import *
import subprocess
def factory():
    s=Path('g3/rapido.cpp').read_text()
    def change(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    change("M pos,pending,last;","bool buy=countlog[0]>0,sell=countlog[1]>0; M pos,pending,last;")
    change("auto fill=[&](int j,double q){","auto fill=[&](int j,double q,bool limited){")
    change("double a=med[l]>0?", "if(!limited)return (med[l]>0&&vol[l]>0)?q:0.; double a=med[l]>0?")
    change("double v=min(want,floor(fraction*med[row+j]));","double v=buy?min(want,floor(fraction*med[row+j])):want;")
    change("fill(j,qty[j])","fill(j,qty[j],buy)")
    change("fill(j,want)","fill(j,want,sell)")
    change("fill(j,pos[j])","fill(j,pos[j],sell)")
    change("used[j]+=abs(delta);","if((delta>0&&buy)||(delta<0&&sell))used[j]+=abs(delta);")
    (U/'lati.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g4priv/lati.cpp -o g4priv/lati.so'.split(),check=True)
    s=inspect.getsource(compiled).replace("P/'rapido.so'","U/'lati.so'").replace('band=.01):','band=.01,buy=1,sell=1):').replace('cnt=np.zeros(n)','cnt=np.zeros(n);cnt[:2]=[buy,sell]')
    d=globals().copy();exec(s,d);return d['compiled']
def valid(y,o,e,sc,buy,sell):
    v=validator(y,o,e,sc,10000.,True)
    mask=np.where(o['qty']>0,buy,sell).astype(bool)
    t=o['day'][mask].astype(int);j=o['id'][mask].astype(int)
    if len(t):
        _,i=np.unique(t*e['op'].shape[1]+j,return_inverse=True)
        q=np.bincount(i,weights=abs(o['qty'][mask]))[i]
        assert (q<=np.floor(S[sc][1]*np.minimum(e['med'][t,j],e['vol'][t,j]))).all()
    return v
def go(e,g,f,rows,fam,tests,counts):
    m=e['m'];full=g=='FULL';mo=e['mo']
    a=load(path(m,g));w3=load(file(e,g,'liq'));new=w3['alternative']
    fast,check,ids,w,q,h,end=f(e,g);arg=getclosurevars(fast).nonlocals['inp']
    b=getclosurevars(check).nonlocals
    ext={};stats=[];nref=0
    for sc in S:
        A={};fv={}
        for tag,ii in [('Z',ids),('W',new)]:
            arg[13]=np.ascontiguousarray(ii,'i')
            for bu,se in [(0,0),(1,0),(0,1),(1,1)]:
                t=sc+tag+str(bu)+str(se);y,o,_=fast(sc,buy=bu,sell=se)
                stats.append(valid(y,o,e,sc,bu,se))
                if bu==se:
                    k=sc+tag+('' if bu else 'n')
                    verify(y,o,a[k],a[k+'o']);nref+=1
                else:ext[t]=y;ext[t+'o']=o
                A[tag,bu,se]=monthly(y,mo)
        def delta(i,j):return 100*(A['W',i,j]-A['Z',i,j])
        r0,rb,rs,r=delta(0,0),delta(1,0),delta(0,1),delta(1,1)
        purchase=(rb-r0+r-rs)*.5;sale=(rs-r0+r-rb)*.5
        np.testing.assert_allclose(r-r0,purchase+sale,atol=1.e-10)
        for period,mask in MASK.items():
            if not full and period not in ('intero','ord22','forti','triennio'):continue
            val=dict(zip(['nessuno','solo_acquisti','solo_vendite','entrambi','tetto','acquisti','vendite','interazione'],
                    [x[mask].sum() for x in (r0,rb,rs,r,r-r0,purchase,sale,r-rb-rs+r0)]))
            rows.append(dict(area=m,gruppo=g,scenario=sc,periodo=period,**val))
        if not full:continue
        for k,r_ in [('relativo',r),('tetto',r-r0),('acquisti',purchase),('vendite',sale)]:tests[sc,k]=r_*100
        for same in (0,1):
            t=sc+'fam'+str(same)
            ix=np.flatnonzero(a['ev'][:,10]==same)
            alt=ids.copy();sel=np.isin(a['label'],ix)
            alt[sel]=new[sel]
            arg[13]=np.ascontiguousarray(alt,'i')
            y,o,_=fast(sc);stats.append(valid(y,o,e,sc,1,1))
            verifica.conto(e,sc,0,alt,w,q,b['br'],b['cp'],b['dist'],y,o)
            ext[t]=y;ext[t+'o']=o;fv[same]=monthly(y,mo)
        for per,mask in MASK.items():
            def add(z):return 100*(z[mask]-A['Z',1,1][mask]).sum()
            same,different=add(fv[1]),add(fv[0]);total=r[mask].sum();inter=total-same-different
            fam.append(dict(area=m,scenario=sc,periodo=per,stessa_n=int(a['ev'][:,10].sum()),diversa_n=int(len(a['ev'])-a['ev'][:,10].sum()),totale=total,
              solo_stessa=same,solo_diversa=different,contributo_stessa=same+inter/2,contributo_diversa=different+inter/2))
    t=np.array(stats);counts.append(dict(area=m,gruppo=g,conti=len(stats),ancore=nref,saldi=t[:,0].sum(),ordini=t[:,1].sum(),errore=t[:,2].max(),cassa_min=t[:,3].min()))
    np.savez(U/(m+'_'+g+'_lati.npz'),**ext)
def run():
    f=factory();rows=[];fam=[];counts=[];uncertainty=[]
    x=pd.read_csv('g4/uscite_mensili.csv')
    for m in ['TR','USA','EU']:
        e=area(m);tests={}
        for g in G:go(e,g,f,rows,fam,tests,counts)
        for sc in S:
            q=x[(x.area==m)&(x.scenario==sc)&(x.limite=='1pct')].pivot(index='mese',columns='regola',values='residuo_pct')
            tests[sc,'riduzione_residuo']=np.array(q.Z-q.W)
        assert len(tests)==20
        for blocco in (6,3,12):
            b=bands(np.stack(list(tests.values()),axis=1),blocco)
            for i,(sc,k) in enumerate(tests):
                uncertainty.append(dict(area=m,scenario=sc,metrica=k,blocco=blocco,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
        print(m,flush=True)
    r=pd.DataFrame(rows);save(r,'lati_tutti');save(r[r.gruppo=='FULL'],'lati');save(fam,'famiglie');save(counts,'audit_lati');save(uncertainty,'bande')
    agg=[]
    for (m,sc,k),v in r[r.gruppo!='FULL'].groupby(['area','scenario','periodo']):
        assert len(v)==30
        agg.append(dict(area=m,scenario=sc,periodo=k,acquisti_positivi=(v.acquisti>1.e-8).sum(),vendite_positive=(v.vendite>1.e-8).sum(),
          acquisti_prevalgono=(v.acquisti>v.vendite+1e-8).sum(),vendite_prevalgono=(v.vendite>v.acquisti+1e-8).sum(),mediana_acquisti=v.acquisti.median(),mediana_vendite=v.vendite.median()))
    save(agg,'lati_meta')
if __name__=='__main__':run()
