"""Eseguire da tmp. Prima dati di vigilia, poi esiti. Rendimenti in punti percentuali."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib,json
from scipy.sparse.csgraph import connected_components
sys.path.insert(0,"tc09")
import conto as tc
O=Path('../op1/out');P=Path('../priv')
def save(rows,key,path=O):
    pd.DataFrame(rows).to_csv(path/(key+'.csv'),index=False,float_format='%.11g')
def compound(x):
    return 100*np.expm1(np.log1p(np.asarray(x)*.01).sum())
def dd(x):return 100*(x/np.maximum.accumulate(x)-1).min()
def code(x):return hashlib.sha256(x.tobytes()).hexdigest()
def cal(d):
    mo=np.flatnonzero(~d.to_period('M').duplicated()&(d>='2022-01-01')&(d<'2025-02-01'))
    assert len(mo)==37
    return mo,d[mo[:-1]].strftime('%Y-%m').to_numpy()
def inputs(m,d,names):
    if m=='TR':
        with np.load('data/fonte/conto_TR/assi.npz') as z:
            np.testing.assert_array_equal(z['names'],names);np.testing.assert_array_equal(z['dates'],d)
        with np.load('data/fonte/conto_TR/barre.npz') as b:
            o,l,hi,c,v,div,sp,obs=np.moveaxis(b['raw'],2,0)
            assert np.all((sp==1)|~np.isfinite(sp))
    else:
        with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as b:
            np.testing.assert_array_equal(b['names'],names)
            k=pd.DatetimeIndex(b['dates']).get_indexer(d)
            assert np.all(np.diff(k)==1) and k.min()>0
            o,l,hi,c,v=[b[key][k].astype(float) for key in ('open','low','high','close','volume')]
            obs=np.isfinite(o);div=np.zeros_like(c)
    valid=(obs==1)&(o>0)&(c>0)&(hi>=l)&(l>0)&(v>0)&(o<=hi*1.00001)&(o>=l*.99999)&(c<=hi*1.00001)&(c>=l*.99999)
    c=np.where(valid,c,np.nan);div=np.nan_to_num(div)
    turn=np.where(valid,v*c,0)
    u=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[names]
    assert u.ammesso.all() and u.gruppo17.notna().all() and u.index.is_unique
    return c,div,turn,u
def pool(t,d,c,div,turn,u,aux=False):
    # La parte di serie considerata termina sempre alla chiusura t.
    after=pd.to_datetime(u.listing,errors='coerce').to_numpy()
    a=turn[t-20:t+1].mean(0)
    p=c[t-252:t+1]
    cash=div[t-252:t+1]
    r=(p[1:]+cash[1:])/p[:-1]-1
    assert len(r)==252
    eligible=np.isfinite(r).all(0)&(np.isnat(after)|(d[t].to_datetime64()>=after))&(a>=1e6)
    if aux:
        eligible=(np.isfinite(r).sum(0)>=240)&(np.isfinite(r[-63:]).sum(0)>=60)&np.isfinite(p[[0,-22,-64,-1]]).all(0)&(np.isnat(after)|(d[t].to_datetime64()>=after))&(a>=1e6)
    def leader(ids,g):
        i=np.lexsort((ids,-a[ids],g));return ids[i[np.r_[True,np.diff(g[i])!=0]]]
    def distinct(ids):
        if not len(ids):return ids
        ids=leader(ids,u.gruppo17.to_numpy()[ids])
        if aux:
            ids=ids[np.nanstd(r[-63:,ids],axis=0)>0]
            if len(ids)<2:return ids
            return leader(ids,connected_components(pd.DataFrame(r[-63:,ids]).corr().to_numpy()>.98,directed=False)[1])
        ids=ids[np.ptp(r[-63:,ids],0)>0]
        if len(ids)<2:return ids
        x=r[-63:,ids];x=x-x.mean(0);x/=np.linalg.norm(x,axis=0)
        return leader(ids,connected_components(x.T@x>.98,directed=False)[1])
    mom=(p[-22]+cash[1:-21].sum(0))/p[0]-1
    freq=(r[:-21]>0).mean(0)
    short=(p[-1]+cash[-63:].sum(0))/p[-64]-1
    cols=dict(M=mom,F=freq,T=short,L=a)
    g={'FULL':distinct(np.flatnonzero(eligible))}
    for n in ([] if aux else range(1,16)):
        for k in 'AB':
            sl=f'{n:02d}{k}';g[sl]=distinct(np.flatnonzero(eligible&u[sl].to_numpy(bool)))
    ids=g['FULL']
    leaders={key:ids[np.lexsort((ids,-score[ids]))] for key,score in cols.items()}
    return g,leaders,cols,eligible.sum()
def probe(e,fx,i,b,j,budget=5000.):
    # La taglia si basa sulla vigilia come nel conto. Disponibilità locale all'apertura.
    # Resta in valuta locale se non compra. Uscita non osservabile segnalata a parte.
    pc=e['pc'][i,j]; px=e['op'][i,j]; exit=e['op'][b,j]
    cash=budget*fx[i];rate=0.0015
    def cap(t):return np.floor(.10*np.nan_to_num(np.minimum(e['med'][t,j],e['vol'][t,j])))
    want=np.floor(.95*cash/pc)
    qty=np.where(e['ok'][i,j]&(px<=pc*1.02),np.minimum(want,cap(i)),0)
    qty=np.maximum(0,qty)
    spent=np.where(qty>0,1+qty*px*(1+rate),0.)
    assert np.all(spent<=cash+1e-8)
    ok=(qty==0)|(e['ok'][b,j]&(qty<=cap(b)))
    dvd=e['div'][i+1:b+1,j].sum(0)
    proceeds=np.where(qty>0,qty*(exit*(1-rate)+dvd)-1,0.)
    val=(cash-spent+proceeds)/fx[b]
    return np.where(ok,100*(val/budget-1),np.nan),qty,want
def pair(j,net,q):
    j=j[(q[j]>0)&np.isfinite(net[j])]
    return j[np.lexsort((j,-net[j]))][:2]
def mean2(j,net):return net[j].mean() if len(j)==2 else np.nan
def main():
    rows=[];halves=[];individual=[];annual=[];names_out=[];stats=[]
    for m in ['TR','USA','EU']:
        e,d,_,names,z,w,quotes,run=tc.markets(m)
        fx=tc.rates(m,d);mo,months=cal(d)
        c,div,turn,u=inputs(m,d,names)
        bm=int(e['bm']);ids=np.arange(len(names))
        with np.load('p09/'+m+'_conti.npz') as ref:y=ref['2020_c1_Z']/fx
        zret=(y[mo[1:]]/y[mo[:-1]]-1)*100
        x8=pd.read_csv('mesi_fasi.csv').query("area==@m and gruppo=='X7' and H==5 and metodo=='F'").set_index('mese').loc[months]
        np.testing.assert_allclose(zret,x8.Z,atol=1.e-8)
        assert np.all((zret>=10)==x8.forte)
        if m=='TR':
            assert sum(zret[:24]<10)==22 and round(compound(zret[:24][zret[:24]<10]),2)==-5.25
        def name(j):return str(u.iloc[j].symbol)
        def label(j):return str(u.iloc[j].indice) if pd.notna(u.iloc[j].indice) else str(u.iloc[j].family)
        choices=[]
        for h,(i,b,month,zr) in enumerate(zip(mo,mo[1:],months,zret)):
            t=i-1
            g,lead,cols,raw=pool(t,d,c,div,turn,u)
            j=g['FULL']; u2=pool(t,d,c,div,turn,u,True)[0]['FULL']
            if h in [0,12,24,35]:
                pre=pool(t,d,c[:i],div[:i],turn[:i],u)
                for k in lead:np.testing.assert_array_equal(pre[1][k],lead[k])
            net,q,want=probe(e,fx,i,b,ids)
            winners=pair(j,net,q);short=pair(lead['M'][:10],net,q)
            opt={k:v[:2] for k,v in lead.items()};opt.update(O=winners,R=short)
            choices.append({k:(list(v) if len(v)==2 else [-1,-1]) for k,v in opt.items()})
            def detail(x):
                if not len(x):return dict(n=0,comprati=0,incompleti=0,mancanti=0,positivi=0,oltre2=0,oltreZ=0,oltre5=0,positivi_pct=np.nan,oltre2_pct=np.nan,oltreZ_pct=np.nan,mediana=np.nan,q75=np.nan,q90=np.nan,coppia=np.nan)
                r=net[x];bought=q[x]>0;ok=np.isfinite(r)&bought
                return dict(n=len(x),comprati=bought.sum(),incompleti=((q[x]<want[x])&bought).sum(),mancanti=(~np.isfinite(r)).sum(),
                    positivi=(ok&(r>0)).sum(),oltre2=(ok&(r>2)).sum(),oltreZ=(ok&(r>zr)).sum(),oltre5=(ok&(r>5)).sum(),
                    positivi_pct=100*(ok&(r>0)).mean(),oltre2_pct=100*(ok&(r>2)).mean(),oltreZ_pct=100*(ok&(r>zr)).mean(),
                    mediana=np.nanmedian(r),q75=np.nanpercentile(r,75),q90=np.nanpercentile(r,90),coppia=mean2(pair(x,net,q),net))
            meta=dict(area=m,mese=month,Z=zr,picco=zr>=10)
            rows.append(dict(**meta,**detail(j),n240=len(u2),oltre2_pct240=detail(u2)["oltre2_pct"],due240=detail(u2)["oltre2"]>=2,prima=raw,ristretta=mean2(short,net),indice=net[bm],
                rosa_oltre2=((net[lead['M'][:10]]>2)&(q[lead['M'][:10]]>0)).sum(),n_rosa=min(10,len(j)),
                vigilia=str(d[t].date()),inizio=str(d[i].date()),fine=str(d[b].date())))
            for k,x in g.items():
                if k!='FULL':halves.append(dict(**meta,meta=k,**detail(x)))
            for k in j:
                individual.append(dict(**meta,simbolo=name(k),codice=names[k],indice=label(k),id=k,netto=net[k],quote=q[k],
                    gruppo=u.iloc[k].gruppo17,**{key:a[k] for key,a in cols.items()},rosa=k in lead['M'][:10]))
            for k,v in opt.items():
                for rank,l in enumerate(v):names_out.append(dict(**meta,scelta=k,rango=rank+1,simbolo=name(l),codice=names[l],indice=label(l),netto=net[l]))
            if h%12==0:
                for stop in ([12,24,36] if not h else [h+12]):
                    period=month[:4] if stop==h+12 else month[:4]+'-'+months[stop-1][2:4]
                    r,qty,_=probe(e,fx,i,mo[stop],ids)
                    p=pair(j,r,qty)
                    ref=probe(e,fx,i,mo[stop],np.array([bm]),10000.)[0][0]
                    annual.append(dict(area=m,periodo=period,n=len(j),eseguiti=(qty[j]>0).sum(),mancanti=np.isnan(r[j]).sum(),positivi=((r[j]>0)&(qty[j]>0)).sum(),
                        mediana=np.nanmedian(r[j]),q75=np.nanpercentile(r[j],75),q90=np.nanpercentile(r[j],90),migliori_due=mean2(p,r),
                        indice=ref,Z=compound(zret[h:stop]),superano_Z=((r[j]>compound(zret[h:stop]))&(qty[j]>0)).sum()))
                    if len(p)==2:stats.append(dict(area=m,periodo=period,indice=name(bm),uno=name(p[0]),due=name(p[1]),tema1=label(p[0]),tema2=label(p[1]),r1=r[p[0]],r2=r[p[1]]))
        np.savez(P/f'scelte_{m}.npz',**{k:np.array([v[k] for v in choices]) for k in choices[0]})
    save(rows,'mesi');save(annual,'periodi');save(names_out,'nomi',P);save(stats,'fissi',P);save(individual,'candidati',P)
    save(halves,'meta',P)
    summary=[]
    for (m,k),v in pd.DataFrame(halves).groupby(['area','meta']):
        for a,b in [('2022-23','2024'),('2022-24','2025')]:
            t=v[(v.mese<b)&~v.picco&(v.n>=2)]
            summary.append(dict(area=m,meta=k,periodo=a,mesi=len(t),diffusi=((t.n>=2)&(t.oltre2_pct>=25)).sum(),con_due=(t.oltre2>=2).sum(),coppia_batte=(t.coppia>t.Z).sum(),oltre2=t.oltre2_pct.mean()))
    save(summary,'panieri')
    groups=[]
    for m,v in pd.DataFrame(rows).groupby('area',sort=False):
        for a,l in [('2022',v[:12]),('2023',v[12:24]),('2024',v[24:]),('2022-23',v[:24]),('2022-24',v)]:
            for k,t in [('tutti',l),('ordinari',l[~l.picco]),('negativi',l[l.Z<0]),('picchi',l[l.picco])]:
                if not len(t):continue
                groups.append(dict(area=m,periodo=a,tipo=k,mesi=len(t),Z=compound(t.Z),validi=(t.n>=2).sum(),n=t.n.mean(),minimo=t.n.min(),massimo=t.n.max(),
                  somma=t.n.sum(),entrati=t.comprati.sum(),mancanti=t.mancanti.sum(),positivi=t.positivi_pct.mean(),oltre2=t.oltre2_pct.mean(),oltreZ=t.oltreZ_pct.mean(),
                  mediana=t.mediana.median(),q75=t.q75.median(),q90=t.q90.median(),coppia=t.coppia.median(),rosa=t.ristretta.median(),
                  diffusi=((t.n>=2)&(t.oltre2_pct>=25)).sum(),pochi=((t.n>=2)&(t.oltre2_pct<10)).sum(),diffusi240=((t.n240>=2)&(t.oltre2_pct240>=25)).sum(),validi240=(t.n240>=2).sum(),con_due240=t.due240.sum(),con_due=(t.oltre2>=2).sum(),con_due5=(t.oltre5>=2).sum(),
                  batte_Z=(t.coppia>t.Z).sum(),batte_rosa=(t.ristretta>t.Z).sum(),rosa_due=(t.rosa_oltre2>=2).sum(),prevale_mediana=(t.mediana>t.Z).sum()))
    save(groups,'ampiezza')
if __name__=='__main__':main()
