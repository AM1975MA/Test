"""Verifica giornaliera e di formazione su W17, ET119, D e NO_CLUSTER, con passaggio a S11."""
from pathlib import Path
from zipfile import ZipFile
import sys,warnings
import pandas as pd,numpy as np
from itertools import combinations
warnings.filterwarnings('ignore',category=RuntimeWarning)
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen'
cat=pd.read_csv(a/'W17/privato/universo.csv')
groups=['FULL']+[f'{k:02}{i}' for k in range(1,16) for i in 'AB']
M=['USA','EU','TR']
for k in range(1,16):
    l=cat[f'{k:02}A'];r=cat[f'{k:02}B']
    assert (l==~r).all()
    for col in ['gruppo17','family','symbol','isin','indice']:
        assert not set(cat.loc[l,col].dropna())&set(cat.loc[r,col].dropna())
with ZipFile(next(inputs.rglob('OLC108*.zip'))) as arc:
    listings=pd.read_csv(arc.open('OLC108/data/UNIVERSE_COVERAGE.csv')).set_index('isin')
overlap=[]
for m,n in combinations(M,2):
    l,r=[cat[cat.market==x] for x in (m,n)]
    for col in ['isin','symbol','family','indice','gruppo17']:
        x,y=set(l[col].dropna()),set(r[col].dropna()); common=x&y
        overlap.append(dict(area_A=m,area_B=n,chiave=col,chiavi_A=len(x),chiavi_B=len(y),comuni=len(common),linee_A=l[col].isin(common).sum(),linee_B=r[col].isin(common).sum(),divisioni_verificate=15,attraversamenti_AB=0))
pd.DataFrame(overlap).to_csv(out/'dipendenza.csv',index=False)
fc=pd.concat([pd.read_csv(x) for x in sorted((b/'D2/et119/out').glob('forecast*.gz'))])
p=pd.read_csv(a/'et12/dati/piani.csv')
p=p[p.date<'2026-11-02']
rows=[];filters=[];universi=[];names_out=[];prim=[];regime=[];momenti=[];parity=[]
def corr(x,y):
    mask=np.isfinite(x)&np.isfinite(y)
    n=mask.sum(-1)
    x=np.where(mask,x,0.);y=np.where(mask,y,0.)
    a=x.sum(-1);b=y.sum(-1)
    r=(n*(x*y).sum(-1)-a*b)/np.sqrt((n*(x*x).sum(-1)-a*a)*(n*(y*y).sum(-1)-b*b))
    return np.where(n>=45,r,np.nan)
for m in M:
    c=cat[cat.market==m].reset_index(drop=True)
    names=pd.Index(c.ticker);n=len(names)
    with np.load(Path('base109')/(m+'.npz')) as file:
        np.testing.assert_array_equal(names,file['names'])
        ds=pd.DatetimeIndex(file['dates']);op=file['open'];cl=file['close']
    last=np.isfinite(cl)&(cl>0)
    first=pd.Series(ds[last.argmax(0)]).where(last.any(0))
    end=pd.Series(ds[len(ds)-1-last[::-1].argmax(0)]).where(last.any(0))
    pd.testing.assert_series_equal(first,pd.to_datetime(c.prima),check_names=False)
    pd.testing.assert_series_equal(end,pd.to_datetime(c.ultima),check_names=False)
    tx=listings.reindex(c['isin']).reset_index()
    venue=tx.symbol.eq(c.symbol)
    listing=pd.to_datetime(tx.listing_first_date).where(venue)
    if m=='TR':
        pd.testing.assert_series_equal(listing,pd.to_datetime(c.listing),check_names=False)
        assert not (first<listing).any()
    stamp=pd.to_datetime(tx.retrieved_utc,utc=True,format='mixed').where(venue)
    universi.append(dict(area=m,linee=n,con_isin=c['isin'].notna().sum(),con_prezzo=first.count(),senza_prezzo=first.isna().sum(),chiusure_finite=last.sum(),senza_prezzo_fino_2024=(first>='2024-01-01').sum(),senza_prezzo_ottobre_2026=(end<'2026-10-01').sum(),quotazione_sede_OLC108=listing.count(),primi_prezzi_pre_listing=(first<listing).sum(),catture_OLC108=stamp.count(),dal_UTC=stamp.min(),al_UTC=stamp.max(),righe_in_quarantena=tx.quarantined_bar_count.where(venue).sum(),pre_listing_fonti=tx.quotes_before_current_listing.where(venue).sum(),serie_storiche_broker_datate=0))
    with np.load(b/f'D2/tmp/prices_{m}.npz') as f:
        dates=pd.DatetimeIndex(f['dates'])
        np.testing.assert_array_equal(names,f['tickers'][:-2])
        o=ds.get_loc(dates[0]);assert ds[o:o+len(dates)].equals(dates)
    plan=p[p.market==m].reset_index(drop=True)
    ix=dates.get_indexer(pd.to_datetime(plan.date));assert ix.min()>=0 and ix[0]==0
    e_ord=np.searchsorted(ix,np.arange(len(dates)),side='right')-1
    log=np.log(cl);lr=np.diff(log,axis=0,prepend=np.nan)
    mom=np.log(op[1:]/cl[:-1]).clip(-.1,.1)+np.log(cl[1:]/op[1:]).clip(-.1,.1)
    # Soglia storica di copertura giornaliera, confrontata sui soli prezzi fino alla vigilia.
    available={};allprices={}
    for d,g in fc[fc.market==m].groupby('date'):
        h=ds.get_loc(d)
        assert d==plan[plan.date.str[:7]==d[:7]].date.min()
        g=g.set_index('ticker').loc[names]
        ok=np.isfinite(lr[h-63:h])
        ref=ok[:,g.position.values>0].sum(1)>=10
        whole=ok.sum(1)>=10
        def admitted(good):
            y=ok&good[:,None]
            return (y.sum(0)>=42)&(y[-21:].sum(0)>=14)
        v,w=admitted(ref),admitted(whole)
        was=g.ok.to_numpy(bool)
        available[d[:7]]=v;allprices[d[:7]]=w
        filters.append(dict(area=m,data=d,ultima_osservazione=ds[h-1].date(),linee=n,ammesse_W19=v.sum(),ammesse_ET119=was.sum(),scarti_ET119=(v!=was).sum(),giorni_diversi_senza_posizioni=(ref!=whole).sum(),scarti_senza_posizioni=(v!=w).sum()))
    status=[];allstatus=[]
    for i,r in plan.iterrows():
        h=o+ix[i];d=r.date
        y=np.isfinite(cl[h-1])&(np.isfinite(lr[h-126:h]).sum(0)>=100)
        fresh=available.get(d[:7],y).copy();w=allprices.get(d[:7],y).copy()
        if d<'2022-01-03' and pd.notna(r.a):
            init=names.get_indexer([r.origin_a,r.origin_b,r.a,r.b]);assert init.min()>=0
            fresh[init]=True;w[init]=True
        status.append(fresh);allstatus.append(w)
    status=np.array(status);allstatus=np.array(allstatus)
    for group in groups:
        keep=c[group].values if group!='FULL' else np.ones(n,bool)
        with np.load(b/f'W19/privato/piani/{group}/{m}_B.npz') as f:
            D=f['D'][0,:,:2];N=f['NO_CLUSTER'][0,:,:2]
            for typ in ['D','NO_CLUSTER']:
                arr=f[typ][0]
                ids=arr[:,:2].astype(int)
                valid=ids[:,0]<n
                assert (valid==plan.a.notna()).all()
                ii=np.flatnonzero(valid)
                j=ids[valid]
                k=ix[valid]+o
                assert keep[j].all() and (j[:,0]!=j[:,1]).all()
                assert status[ii[:,None],j].all()
                noext=(~allstatus[ii[:,None],j]).any(axis=1)
                ticks=ds[k].to_numpy()[:,None]
                stale=~np.isfinite(cl[k[:,None]-1,j])
                pre=(first.to_numpy()[j]>=ticks)|pd.isna(first.to_numpy()[j])
                post=(end.to_numpy()[j]<ticks)
                earlier=listing.to_numpy()[j]>ticks
                wa=arr[valid,2]
                orig=j.copy()
                ap=arr[valid,6].astype(bool)
                for pos,col in enumerate(('origin_a','origin_b')):orig[ap,pos]=names.get_indexer(plan.loc[ii[ap],col])
                mb=mom[k[:,None,None]-np.arange(64,1,-1)[None,:,None],orig[:,None,:]]
                mask=np.isfinite(mb).all(2)
                diff=np.where(mask,mb[:,:,0],0.).sum(1)-np.where(mask,mb[:,:,1],0.).sum(1)
                pred=np.where((mask.sum(1)<50)|(abs(diff)<1.e-12),.5,np.where(diff>0,2/3,1/3))
                np.testing.assert_allclose(pred,wa,rtol=0,atol=1.e-12)
                v=(log[k[:,None,None]-1,j[:,None,:]]-log[k[:,None,None]-1-np.array([21,126])[None,:,None],j[:,None,:]])
                test=np.isfinite(v).all(axis=(1,2))&(((v[:,:,0]-v[:,:,1])*np.sign(wa-.5)[:,None])>0).all(1)
                full=np.isfinite(log[k[:,None]-64,j]).all(1)
                wa2=np.where(test&full,.5+np.sign(wa-.5)*.25,wa)
                np.testing.assert_allclose(wa2,arr[valid,3],atol=1.e-12,rtol=0)
                # Finestra di 63 rendimenti ricostruita a ogni singola apertura, senza somme che attraversino la data.
                active=valid[e_ord]
                h=np.where(active)[0]+o
                js=ids[e_ord[active]]
                ret=lr[h[:,None,None]-np.arange(63,0,-1)[None,:,None],js[:,None,:]]
                rho=corr(ret[:,:,0],ret[:,:,1])
                mode=f[typ+'_mode'][0]
                assert np.array_equal(mode[active],(rho<.7).astype(np.uint8))
                assert (mode[~active]==0).all()
                assert (ds[h-1]<ds[h]).all()
                born=(first.to_numpy()[js]>=ds[h].to_numpy()[:,None])
                rows.append(dict(area=m,gruppo=group,piano=typ,formazioni=len(j),sedute=len(dates),sedute_attive=len(h),assegnazioni_giornaliere=js.size,fuori_maschera=(~keep[j]).sum(),formazioni_senza_chiusura_precedente=stale.any(1).sum(),prima_data_senza_chiusura=ds[k[stale.any(1)]].min().date() if stale.any() else '',prima_di_quotazione=earlier.sum(),senza_storia_precedente=pre.sum(),dopo_ultima_serie=post.sum(),prima_di_storia_giornaliera=born.sum(),formazioni_non_ammissibili_senza_posizioni=noext.sum(),coppie_diverse_D_NC=(D!=N).any(axis=1).sum(),scarti_pesi=0,scarti_modalita=0))
                if group=='FULL':
                    for r,i in enumerate(ii):
                        names_out.append(dict(area=m,piano=typ,data=plan.date[i],precedente=ds[k[r]-1].date(),fonte_ammissibilita='ET119' if plan.date[i][:7] in available else '126_giorni_con_deroga',senza_storia=pre[r].sum(),senza_chiusura_ieri=stale[r].sum(),oltre_fine=post[r].sum(),inseriti_dopo_U91=(c.origine.values[j[r]]=='AGGIUNTO').sum(),F7_applicato=ap[r],azione_locale=not bool(arr[i,5])))
    print(m,'ok',flush=True)
for path,data in [('universi',universi),('filtro',filters),('decisioni',names_out),('sedute',rows)]:
    frame=pd.DataFrame(data);frame.to_csv(out/(path+'.csv'),index=False)
    print(path,frame.groupby('area').sum(numeric_only=True).to_string())
