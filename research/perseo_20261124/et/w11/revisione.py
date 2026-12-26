"""Verifica W11 dai saldi interni W10 e dal giornale degli ordini, senza i motori di selezione e di conto."""
from pathlib import Path
import numpy as np
import pandas as pd

W=Path(__file__).resolve().parent
ROOT=W.parent
OLD=ROOT/'W10'
MODELS=['R'+r+'_'+k for r in ['10','01','100'] for k in ['UNICA','E0013','E0414']]+['H_UNICA','H_E0013','H_E0414','H_S11']
SCEN=['base','ritardo1','ritardo2','costi30','stop50','volume1','combinato']

def decisioni(m,calendar):
    stats=pd.read_csv(OLD/f'{m}_interni.csv',parse_dates=['mese','fino'])
    archived=pd.read_csv(OLD/f'{m}_scelte.csv',parse_dates=['mese','fino'])
    assert len(stats)==34*13 and len(archived)==34*2
    assert (stats.area==m).all() and stats.errore_prefisso.abs().max()<1.e-7
    assert calendar[27]==pd.Timestamp('2022-04-01') and calendar[48]==pd.Timestamp('2024-01-02')
    ref=pd.read_csv(W/'scelte.csv',parse_dates=['mese','fino'])
    ref=ref[ref.area==m]
    assert not ref.duplicated(['modello','mese']).any()
    paths=[];blocked=[]
    for b in range(48,82):
        d,cut=calendar[b],calendar[b-1]
        z=stats[(stats.mese==d)&(stats.fino==cut)].set_index('strategia').loc[MODELS]
        assert len(z)==13 and z.DD.between(0,1,inclusive='left').all() and (z.saldo>0).all()
        allowed=z.DD<=z.DD.iloc[0]+1e-12
        if not allowed.iloc[9:].any():blocked.append(d)
        # Capitale equivalente corretto per il rischio, senza confrontare i logaritmi.
        haircut=((1-z.DD)/(1-z.DD.iloc[0])).clip(upper=1)
        fund=z.saldo
        years=(cut-calendar[27]).days/365.2425
        scores={'rigido':fund.where(allowed),'libero':fund,'meta':fund*np.sqrt(haircut),
                'graduale':fund*haircut,'doppio':fund*haircut**2,'annuo':fund*haircut**years}
        decided={'Ridge':MODELS[0]}
        for label,n in [('Locale',9),('Esteso',13)]:
            for rule,s in scores.items():
                pool=s.iloc[:n]
                decided[label+'_'+rule]=pool[pool>=pool.max()-1.e-7].index[0]
            prev=archived[(archived.mese==d)&(archived.fino==cut)&(archived.selettore==label)]
            assert prev.scelta.item()==decided[label+'_rigido']
        if m=='TR':
            inside=pd.Period('2025-06')<=d.to_period('M')<=pd.Period('2026-07')
            assert inside==(d in blocked)
            for name,flag in [('solo14',inside),('fuori14',not inside)]:
                decided[name]=decided['Esteso_graduale' if flag else 'Esteso_rigido']
        paths.append(decided)
    reconstructed=pd.DataFrame(paths,index=calendar[48:82])
    published=reconstructed.drop(columns=['Ridge','solo14','fuori14'],errors='ignore')
    assert len(ref)==len(paths)*len(published.columns)
    assert (ref.fino==ref.mese.map(dict(zip(calendar[48:82],calendar[47:81])))).all()
    pd.testing.assert_frame_equal(published.sort_index(axis=1),
        ref.pivot(index='mese',columns='modello',values='scelta').sort_index(axis=1),check_names=False,check_freq=False)
    print(m,'scelte',len(ref),'veto totale',len(blocked),'graduale diverso da libero',
        (reconstructed.Esteso_graduale!=reconstructed.Esteso_libero).sum())
    return reconstructed

def audit(m):
    g=np.load(ROOT/f'rebuild/senza/grid_{m}d2.npz')
    days=pd.DatetimeIndex(g['dates'])
    cal=days[~days.to_period('M').duplicated()]
    assert len(cal)==83 and cal[-1]==days[-1]==pd.Timestamp('2026-11-02')
    choices=decisioni(m,cal)
    first,final=days.get_loc(cal[48]),len(days)-1
    n=final-first
    month=cal[48:82].searchsorted(days[first:final],side='right')-1
    dist=g['dist']
    if m=='TR':
        z=np.load(ROOT/'conto_TR/barre.npz')
        o,lo,hi,c,vol,div,sp,ind=np.moveaxis(z['raw'],2,0)
        pc=z['pc'];obs=(pc>0)&(o>0)&np.isfinite(o)
        mark=pd.DataFrame(np.where(obs,o,np.nan)).ffill().fillna(1).to_numpy()
        div=np.nan_to_num(div)
        ok=(ind==1)&(vol>0)&(lo>0)&(hi>=lo)&(c>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
        vol=np.where(ok,vol,0.)
    else:
        mark=g['O'];lo=np.where(g['low_observed'],g['L'],np.nan);pc=g['PC'];obs=g['observed']
        div=np.zeros_like(mark)
        raw=np.load(ROOT/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz')
        ix=pd.DatetimeIndex(raw['dates']).get_indexer(days)
        vol=np.nan_to_num(raw['volume'][ix])
    fnav=np.load(W/f'{m}_nav.npz')
    ledger=np.load(W/f'{m}_ordini.npz')
    tab=pd.read_csv(W/'conti.csv')
    tab=tab[tab.area==m].set_index(['modello','scenario'])
    assert len(tab)==len(ledger.files) and tab.index.is_unique
    baseline=np.load(OLD/f'{m}_ordini.npz')
    assert set(fnav.files)==set(ledger.files)=={k+'_'+s for k in choices for s in SCEN}
    err=[];mov=stops=0;worst_fee=0.;posdiv=0
    for label in choices:
        wide=choices[label].str.endswith(('E0013','E0414','S11')).to_numpy()[month]
        for s in SCEN:
            key=label+'_'+s
            x=fnav[key];a=ledger[key]
            if label in ['Ridge','Esteso_rigido','Locale_rigido']:
                old='R10_UNICA' if label=='Ridge' else label.split('_')[0]
                np.testing.assert_array_equal(a,baseline[old+'_'+s])
            t=a['day'].astype(int); j=a['id'].astype(int); q=a['qty']; st=a['stop'].astype(bool)
            lag={'ritardo1':1,'ritardo2':2,'combinato':1}.get(s,0)
            assert np.all(t[:-1]<=t[1:]) and first+lag<=t.min()<=t.max()<final and np.all(obs[t,j])
            assert (q==q.round()).all() and np.all(q!=0) and np.all(q[st]<0)
            if m=='TR' and label=='Esteso_graduale':
                daily=pd.DataFrame({'t':t,'j':j,'qty':np.abs(q)}).groupby(['t','j']).qty.sum().reset_index()
                ratio=daily.qty/np.where(vol[daily.t,daily.j]>0,vol[daily.t,daily.j],np.nan)
                assert ratio.notna().all()
                if s=='base':
                    for r in daily[ratio>1].itertuples():
                        mask=(t==r.t)&(j==r.j)
                        print('Quantità oltre il volume giornaliero',days[r.t].date(),q[mask].sum(),vol[r.t,r.j], 'stop',st[mask].any())
                if s=='combinato': print('Quota massima volume giornaliero, combinato',ratio.max())
            if s in ['volume1','combinato']:
                h=q>0
                past=vol[t[h,None]-np.arange(1,21),j[h,None]]
                assert (q[h]<=np.floor(np.median(past,axis=1)*.01)).all()
            u,sub=np.unique(j,return_inverse=True)
            delta=np.zeros((n,len(u)));np.add.at(delta,(t-first,sub),q)
            held=delta.cumsum(axis=0)
            assert held.min()>=0 and np.all(held[t[st]-first,sub[st]]==0)
            # Verifica sia gli stop registrati sia l'assenza di trigger omessi.
            rows=np.arange(first,final)
            lagdays=np.maximum(rows-lag,first)
            barrier=pc[first:final,u]*(1-np.where(wide[lagdays-first,None],dist[lagdays[:,None],u],.055))
            lows=lo[first:final,u];opens=mark[first:final,u]
            stop_hold=np.zeros_like(delta);np.add.at(stop_hold,(t[st]-first,sub[st]),-q[st])
            trigger=obs[first:final,u]&((opens<=barrier)|((lows>0)&(lows<=barrier)))&((held+stop_hold)>0)
            assert np.array_equal(trigger,stop_hold>0)
            price=mark[t,j].copy()
            slip=.005 if s in ['stop50','combinato'] else .001
            price[st]=np.minimum(price[st],barrier[t[st]-first,sub[st]])*(1-slip)
            np.testing.assert_allclose(price,a['price'],rtol=0,atol=1.e-8)
            fee=1.+np.abs(price*q)*(.003 if s in ['costi30','combinato'] else .0015)
            worst_fee=max(worst_fee,np.max(np.abs(fee-a['fee'])))
            assert np.min(10000-np.cumsum(q*price+fee))>=-1.e-6
            cash=10000-np.bincount(t-first,weights=price*q+fee,minlength=n).cumsum()
            dividends=(held*div[first+1:final+1,u]).sum(axis=1).cumsum()
            posdiv+=int(dividends[-1]>0)
            value=np.r_[10000,cash+dividends+(held*mark[first+1:final+1,u]).sum(axis=1)]
            row=tab.loc[(label,s)]
            assert row.ordini==len(a) and row.stop==st.sum() and abs(fee.sum()-row.costi)<1.e-7
            assert row.cambi==(choices[label].values[1:]!=choices[label].values[:-1]).sum()
            growth=100*np.expm1(np.log(value[-1]/10000)*365.2425/(days[-1]-days[first]).days)
            draw=100*(1-(value/np.maximum.accumulate(value)).min())
            np.testing.assert_allclose([row.finale,row.CAGR,row.DD],[value[-1],growth,draw],atol=1.e-7,rtol=0.)
            err.append(np.max(np.abs(value-x)))
            mov+=len(a);stops+=st.sum()
    assert max(err)<1.e-6 and worst_fee<1.e-8
    print(m,'conti',len(err),'movimenti',mov,'stop',stops,'con dividendi positivi',posdiv,'errore NAV',max(err),'errore spese',worst_fee)


def incertezza():
    # Calcolo con pesi di frequenza per mese a partire dai NAV, senza usare i rendimenti esportati.
    starts=np.random.default_rng(11026).integers(34,size=(10000,6))
    freq=np.zeros((10000,34))
    for k in range(34):
        freq[np.arange(10000),(starts[:,k//6]+k%6)%34]+=1
    assert (freq.sum(1)==34).all()
    sample=np.vstack([np.ones(34),freq])
    issues=[]
    for m in ['TR','USA','EU']:
        dates=pd.DatetimeIndex(np.load(ROOT/f'rebuild/senza/grid_{m}d2.npz')['dates'])
        mo=np.flatnonzero(~dates.to_period('M').duplicated())[48:]
        nav=np.load(W/f'{m}_nav.npz')
        def returns(name):
            values=nav[name+'_base'][mo-mo[0]]
            r=np.log(values[1:]/values[:-1])
            return 100*np.expm1(sample@r*365.2425/(dates[mo[-1]]-dates[mo[0]]).days)
        for group in ['Esteso','Locale']:
            grad=returns(group+'_graduale')
            for other in ['Ridge',group+'_rigido',group+'_libero']:
                issues.append(grad-returns(other))
    mat=np.array(issues)
    assert mat.shape==(18,10001)
    d,rep=mat[:,0],mat[:,1:]
    sigma=np.std(rep,axis=1,ddof=1)
    include=sigma>1.e-10
    q=np.quantile(np.max(np.abs(rep[include]-d[include,None])/sigma[include,None],axis=0),.95)
    print('quantile simultaneo',q,'bande non degeneri',include.sum(),'bande sopra zero',(d-q*sigma>1.e-8).sum())
    bounds=np.column_stack((d,d-q*sigma,d+q*sigma))
    print('TR esteso contro Ridge, rigido, libero',bounds[:3].round(4))
    if (W/'bande.csv').exists():
        table=pd.read_csv(W/'bande.csv')
        np.testing.assert_allclose(bounds,table[['deltaCAGR','inf','sup']].to_numpy(),atol=1.e-7,rtol=0.)
    return bounds

if __name__=='__main__':
    for m in ['TR','USA','EU']:audit(m)
    incertezza()
