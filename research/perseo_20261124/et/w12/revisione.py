"""Verifica W12 senza importare il selettore né il simulatore.

Ricostruisce le scelte dai saldi W10, i patrimoni dai movimenti e le
bande dalle curve giornaliere. Dipende dalle serie e dai fit del progetto.
"""
from pathlib import Path
import numpy as np
import pandas as pd

W = Path(__file__).resolve().parent
ROOT, OLD = W.parent, W.parent/'W10'
AREAS = ['TR', 'USA', 'EU']
MODELS = ['R'+r+'_'+k for r in ['10','01','100'] for k in ['UNICA','E0013','E0414']] + ['H_UNICA','H_E0013','H_E0414','H_S11']
FIXED = [MODELS[0],*MODELS[9:]]
SCEN = ['base','ritardo1','ritardo2','costi30','stop50','volume1','combinato']
# Indici nella griglia congelata, in ordine di priorità per gli ex aequo.
DROP = {'tutti':(), 'noE':(11,), 'noS':(12,), 'noES':(11,12),
        'noFamE':(2,5,8,11), 'noFamES':(2,5,8,11,12)}

def input_dates(m):
    with np.load(OLD/f'maschere_{m}.npz') as src:
        days = pd.DatetimeIndex(src['dates'])
    assert days.is_unique and days.is_monotonic_increasing
    cal = days[~days.to_period('M').duplicated()]
    assert len(cal)==83 and cal[-1]==days[-1]==pd.Timestamp('2026-11-02')
    assert cal[27]==pd.Timestamp('2022-04-01') and cal[48]==pd.Timestamp('2024-01-02')
    fits = pd.read_csv(OLD/f'{m}_fit.csv',parse_dates=['esecuzione','ultimo','ultimo_target'])
    ix = days.get_indexer(fits.esecuzione)
    target = days.get_indexer(fits.ultimo_target)
    assert (target>=0).all() and (fits.gruppi>=12).all() and (fits.area==m).all()
    np.testing.assert_array_equal(ix, np.load(OLD/f'{m}_fit.npz')['I'])
    np.testing.assert_array_equal(days.get_indexer(fits.ultimo),ix-1)
    np.testing.assert_array_equal(ix-target,fits.distanza)
    assert (fits.distanza>=5).all()
    np.testing.assert_array_equal(ix[-34:],days.get_indexer(cal[48:82])+1)
    s11 = pd.read_csv(ROOT/'W09/storico_s11.csv')
    assert s11.inizio.tolist()==cal[48:82:3].strftime('%Y-%m').tolist()
    assert (s11.ultima<s11.inizio).all() and (s11.righe.diff().dropna()>0).all()
    print(m,'fit Ridge',len(fits),'distanza minima',min(ix-target))
    return days,cal

def decisions(m,cal):
    stats = pd.read_csv(OLD/f'{m}_interni.csv',parse_dates=['mese','fino'],float_precision='round_trip')
    assert len(stats)==34*13 and (stats.area==m).all() and stats.errore_prefisso.abs().max()<1.e-7
    assert not stats.duplicated(['mese','strategia']).any()
    rows=[]
    for b in range(48,82):
        d,cut = cal[b],cal[b-1]
        z = stats[(stats.mese==d)&(stats.fino==cut)].set_index('strategia').loc[MODELS]
        assert len(z)==13 and z.DD.between(0,1,inclusive='left').all() and (z.saldo>0).all()
        allowed = z.DD<=z.DD.iloc[0]+1e-12
        haircut = ((1-z.DD)/(1-z.DD.iloc[0])).clip(upper=1)
        scores = {'rigido':z.saldo.where(allowed), 'libero':z.saldo, 'graduale':z.saldo*haircut}
        for label,idx in DROP.items():
            for rule,s in scores.items():
                pool = s.drop([MODELS[i] for i in idx])
                win = pool[pool>=pool.max()*np.exp(-1.e-12)].index[0]
                rows.append([d,cut,label+'_'+rule,win,z.saldo[win],z.DD[win],z.DD.iloc[0]])
    result = pd.DataFrame(rows,columns='mese fino modello scelta saldo DD DD0'.split())
    prev = pd.read_csv(ROOT/'W11/scelte.csv',parse_dates=['mese','fino'])
    prev = prev[(prev.area==m)&prev.modello.isin(['Esteso_'+k for k in scores])].copy()
    prev['modello']=prev.modello.str.replace('Esteso_','tutti_')
    keys = ['mese','fino','modello']
    def ordered(v):
        return v.set_index(keys)[['scelta','saldo','DD','DD0']].sort_index()
    pd.testing.assert_frame_equal(ordered(result[result.modello.str.startswith('tutti_')]),ordered(prev),rtol=0,atol=1.e-7)
    return result

def verify_choices(m,cal):
    expected = decisions(m,cal)
    reported = pd.read_csv(W/'scelte.csv',parse_dates=['mese','fino'])
    ref = reported[reported.area==m]
    assert not ref.duplicated(['modello','mese']).any()
    fixed = ref[ref.modello.isin(FIXED)]
    assert (fixed.scelta==fixed.modello).all()
    sel = ref[~ref.modello.isin(FIXED)]
    assert len(sel)==len(expected)
    keys = ['mese','fino','modello']
    compare = expected.merge(sel,on=keys,validate='1:1',suffixes=('_expected',''))
    assert len(compare)==612 and (compare.scelta_expected==compare.scelta).all()
    for c,tol in [('saldo',1.e-7),('DD',1.e-12),('DD0',1.e-12)]:
        if c in sel:
            np.testing.assert_allclose(compare[c+'_expected'],compare[c],rtol=0,atol=tol)
    daily = expected.pivot(index='mese',columns='modello',values='scelta')
    for k in FIXED:
        daily[k]=k
    print(m,'selezioni verificate',len(sel))
    return daily

def audit(m):
    days,cal = input_dates(m)
    choices = verify_choices(m,cal)
    g = np.load(ROOT/f'rebuild/senza/grid_{m}d2.npz')
    np.testing.assert_array_equal(days,g['dates'])
    # Errori di calendario nelle classificazioni di fase cambierebbero
    # l'interpretazione anche se non incidessero sul selettore.
    phase = pd.read_csv(W/f'{m}_fasi.csv',parse_dates=['vigilia'])
    h = days.get_indexer(cal[48:82])-1
    np.testing.assert_array_equal(days[h],phase.vigilia)
    assert (phase.area==m).all() and (phase.indice==g['bm'].item()).all()
    assert phase.mese.tolist()==cal[48:82].strftime('%Y-%m').tolist()
    close = g['C']
    ix = list(g['tickers']).index(g['bm'].item())
    with np.errstate(divide='ignore',invalid='ignore'):
        changes=close[h]/close[h-63]
    np.testing.assert_allclose(phase.ret63,changes[:,ix]-1,atol=1.e-12,rtol=0.)
    seen=g['low_observed'].astype(bool)
    valid=(seen[h]&seen[h-63]&np.isfinite(changes))[:,:-2]
    np.testing.assert_array_equal(phase.n,valid.sum(1))
    np.testing.assert_allclose(phase.ampiezza,(valid&(changes[:,:-2]>1)).sum(1)/valid.sum(1),atol=1.e-12,rtol=0.)
    first,final = days.get_loc(cal[48]),len(days)-1
    n = final-first
    month = cal[48:82].searchsorted(days[first:final],side='right')-1
    dist = g['dist']
    if m=='TR':
        z = np.load(ROOT/'conto_TR/barre.npz')
        o,lo,hi,c,vol,div,sp,ind = np.moveaxis(z['raw'],2,0)
        pc=z['pc']
        obs=(pc>0)&(o>0)&np.isfinite(o)
        mark=pd.DataFrame(np.where(obs,o,np.nan)).ffill().fillna(1).to_numpy()
        div=np.nan_to_num(div)
        ok=(ind==1)&(vol>0)&(lo>0)&(hi>=lo)&(c>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
        vol=np.where(ok,vol,0.)
    else:
        mark=g['O']
        lo=np.where(g['low_observed'],g['L'],np.nan)
        pc,obs=g['PC'],g['observed']
        div=np.zeros_like(mark)
        raw=np.load(ROOT/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz')
        ix=pd.DatetimeIndex(raw['dates']).get_indexer(days)
        assert ix.min()>=20 and np.all(np.diff(ix)==1)
        vol=np.nan_to_num(raw['volume'][ix])
    fnav=np.load(W/f'{m}_nav.npz')
    ledger=np.load(W/f'{m}_ordini.npz')
    tab=pd.read_csv(W/'conti.csv')
    tab=tab[tab.area==m].set_index(['modello','scenario'])
    exported=pd.read_csv(W/'mesi.csv')
    monthly=exported[exported.area==m].pivot(index=['modello','scenario'],columns='mese',values='logret')
    assert monthly.columns.tolist()==cal[48:82].strftime('%Y-%m').tolist()
    assert set(monthly.index)==set(tab.index)
    assert len(tab)==len(ledger.files) and tab.index.is_unique
    prev={i:[np.load(ROOT/f'W{i}/{m}_{name}.npz') for name in ['nav','ordini']] for i in (10,11)}
    assert set(fnav.files)==set(ledger.files)=={k+'_'+s for k in choices for s in SCEN}
    err=[];mov=stops=0;worst_fee=0.;posdiv=0
    for label in choices:
        wide=choices[label].str.endswith(('E0013','E0414','S11')).to_numpy()[month]
        for s in SCEN:
            key=label+'_'+s
            x=fnav[key];a=ledger[key]
            if label in FIXED or label.startswith('tutti_'):
                base=prev[10 if label in FIXED else 11]
                old=key.replace('tutti_','Esteso_')
                np.testing.assert_array_equal(x,base[0][old])
                np.testing.assert_array_equal(a,base[1][old])
            t=a['day'].astype(int); j=a['id'].astype(int); q=a['qty']; st=a['stop'].astype(bool)
            lag={'ritardo1':1,'ritardo2':2,'combinato':1}.get(s,0)
            assert np.all(t[:-1]<=t[1:]) and first+lag<=t.min()<=t.max()<final and np.all(obs[t,j])
            assert (q==q.round()).all() and np.all(q!=0) and np.all(q[st]<0)
            assert (np.diff(3*t+np.where(st,2,q>0))>=0).all()
            if s in ['volume1','combinato']:
                h=q>0
                past=vol[t[h,None]-np.arange(1,21),j[h,None]]
                assert (q[h]<=np.floor(np.median(past,axis=1)*.01)).all()
            u,sub=np.unique(j,return_inverse=True)
            delta=np.zeros((n,len(u)));np.add.at(delta,(t-first,sub),q)
            held=delta.cumsum(axis=0)
            assert held.min()>=0 and np.all(held[t[st]-first,sub[st]]==0)
            # Ricostruire gli stop da aperture, minimi e consistenze prima dello stop.
            lagdays=np.maximum(np.arange(first,final)-lag,first)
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
            anchors=value[days.get_indexer(cal[48:])-first]
            np.testing.assert_allclose(monthly.loc[(label,s)].to_numpy(),np.log(anchors[1:]/anchors[:-1]),atol=1.e-11,rtol=0)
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

def bands():
    starts=np.random.default_rng(12026).integers(34,size=(10000,6))
    freq=np.zeros((10000,34))
    for k in range(34):
        freq[np.arange(10000),(starts[:,k//6]+k%6)%34]+=1
    assert (freq.sum(1)==34).all()
    sample=np.vstack([np.ones(34),freq])
    issues=[]
    for m in AREAS:
        dates=pd.DatetimeIndex(np.load(OLD/f'maschere_{m}.npz')['dates'])
        mo=np.flatnonzero(~dates.to_period('M').duplicated())[48:]
        nav=np.load(W/f'{m}_nav.npz')
        def returns(name):
            values=nav[name+'_graduale_base'][mo-mo[0]]
            r=np.log(values[1:]/values[:-1])
            return 100*np.expm1(sample@r*365.2425/(dates[mo[-1]]-dates[mo[0]]).days)
        grad=returns('tutti')
        for other in list(DROP)[1:]:
            issues.append(grad-returns(other))
    mat=np.array(issues)
    assert mat.shape==(15,10001)
    d,rep=mat[:,0],mat[:,1:]
    sigma=np.std(rep,axis=1,ddof=1)
    include=sigma>1.e-10
    q=np.quantile(np.max(np.abs(rep[include]-d[include,None])/sigma[include,None],axis=0),.95)
    print('quantile simultaneo',q,'bande non degeneri',include.sum(),'bande sopra zero',(d-q*sigma>1.e-8).sum())
    bounds=np.column_stack((d,d-q*sigma,d+q*sigma))
    print('Ordine',AREAS,list(DROP)[1:])
    print(bounds.round(6))
    if (W/'bande.csv').exists():
        table=pd.read_csv(W/'bande.csv')
        if {'deltaCAGR','inf','sup'}.issubset(table):
            keys=['deltaCAGR','inf','sup']
            np.testing.assert_allclose(sorted(map(tuple,bounds)),sorted(map(tuple,table[keys].to_numpy())),atol=1.e-7,rtol=0.)
    return bounds

if __name__=='__main__':
    assert __debug__, 'Eseguire con le asserzioni attive'
    for m in AREAS:
        audit(m)
    bands()
