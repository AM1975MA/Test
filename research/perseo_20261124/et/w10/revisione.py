"""Prima fase indipendente su W10. Diagnosi successiva con il simulatore W10."""
from pathlib import Path
import numpy as np
import pandas as pd

base=Path('W10')
def audit(m):
    def csv(tag): return pd.read_csv(base/f'{m}_{tag}.csv')
    z=np.load(f'rebuild/senza/grid_{m}d2.npz')
    days=pd.DatetimeIndex(z['dates'])
    starts=pd.Series(days).groupby(days.to_period('M')).min()
    ix=days.get_indexer(starts[48:])
    assert starts.index[48]==pd.Period('2024-01') and starts.iloc[-1]==pd.Timestamp('2026-11-02')
    tabs=csv('interni')
    sel=csv('scelte')
    names=['R'+a+'_'+b for a in ('10','01','100') for b in ('UNICA','E0013','E0414')]+['H_UNICA','H_E0013','H_E0414','H_S11']
    exclusions=[]
    assert len(sel)==68 and len(tabs)==442 and tabs.errore_prefisso.abs().max()<1.e-7
    for j in range(48,82):
        d=str(starts.iloc[j].date())
        f=str(starts.iloc[j-1].date())
        u=tabs.query('mese==@d and fino==@f').set_index('strategia')
        v=sel.query('mese==@d and fino==@f').set_index('selettore')
        assert len(u)==13 and len(v)==2
        allowed=u.DD<=u.loc['R10_UNICA','DD']+1e-12
        if not allowed.loc[names[9:]].any():exclusions.append(d[:7])
        for method,count in [('Locale',9),('Esteso',13)]:
            candidates=u.saldo.where(allowed).reindex(names[:count])
            winner=candidates.idxmax()
            assert winner==v.loc[method,'scelta'] and candidates.max()==v.loc[method,'saldo']
    fits=csv('fit')
    assert fits.distanza.min()>=5 and (fits.ultimo<fits.esecuzione).all() and (fits.ultimo_target<fits.esecuzione).all()
    accounts=csv('conti'); nav=np.load(base/f'{m}_nav.npz')
    orders=np.load(base/f'{m}_ordini.npz')
    assert len(nav.files)==len(orders.files)==len(accounts)
    a=z['O'];raw=None
    if m=='TR':
        raw=np.load('conto_TR/barre.npz')['raw']
        previous=np.load('conto_TR/barre.npz')['pc']
        price=pd.DataFrame(np.where((raw[:,:,0]>0)&(previous>0),raw[:,:,0],np.nan)).ffill().fillna(1).to_numpy()
    worst=0.;moves=0;worst_fee=0.
    for row in accounts.itertuples():
        s=row.scenario;k=row.modello+'_'+s;f=orders[k];x=nav[k]
        nominal=m=='TR' and s not in ('rettificate','frazioni')
        assert len(f)==row.ordini and f['stop'].sum()==row.stop
        t=f['day'].astype(int);j=f['id'].astype(int)
        assert np.all(t[:-1]<=t[1:]) and ix[0]<=t.min() and t.max()<ix[-1]
        q=f['qty']
        if 'frazioni' not in s: assert (q==np.round(q)).all()
        market=price if nominal else a
        trade=q*f['price']
        fee=1.+np.abs(trade)*(.003 if s in ('costi30','combinato') else .0015)
        assert abs(fee.sum()-row.costi)<1e-6
        worst_fee=max(worst_fee,np.max(np.abs(fee-f['fee'])))
        st=f['stop']>0
        assert np.allclose(f['price'][~st],market[t[~st],j[~st]],atol=1.e-8,rtol=0.)
        # Ricostruzione delle variazioni di patrimonio direttamente dai profitti
        # giornalieri e dai prezzi degli ordini, senza ricorrere ai saldi del motore.
        u,inv=np.unique(j,return_inverse=True)
        pos=np.zeros((len(x)-1,len(u)))
        np.add.at(pos,(t-ix[0],inv),q)
        pos=pos.cumsum(axis=0)
        assert pos.min()>=-1.e-6
        changes=np.diff(market[ix[0]:,u],axis=0)
        if nominal: changes+=np.nan_to_num(raw[ix[0]+1:,u,5])
        adjustment=q*(market[t,j]-f['price'])-fee
        pnl=(changes*pos).sum(1)+np.bincount(t-ix[0],weights=adjustment,minlength=len(pos))
        reconstructed=10000+np.r_[0,pnl.cumsum()]
        worst=max(worst,abs(reconstructed-x).max())
        assert abs(reconstructed[-1]-row.finale)<1e-6
        assert abs(100*np.expm1(np.log(reconstructed[-1]/10000)*365.2425/(days[-1]-days[ix[0]]).days)-row.CAGR)<1.e-7
        assert abs(100*(1-reconstructed/np.maximum.accumulate(reconstructed)).max()-row.DD)<1.e-7
        moves+=len(f)
    assert worst<1.e-6 and worst_fee<1.e-8
    print(m,len(sel),len(tabs),len(fits),fits.distanza.min(),len(accounts),moves,worst,worst_fee,exclusions)
for area in ['TR','USA','EU']:audit(area)

# Diagnosi di dipendenza. Cambia soltanto la coppia del segnale di
# risalita U24 nelle 9 regole locali. Il motore è quello di W10.
def sensitivity(m):
    import conto
    q=conto.carica(m);cl=np.where(q['low_observed'],q['C'],np.nan)
    days=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~days.to_period('M').duplicated())
    ix=pd.Index(q['tickers']);market=pd.Series(cl[:,ix.get_loc(q['bm'].item())])
    up=(market>market.ewm(span=21,min_periods=21,adjust=False).mean())&(market>market.shift(5))
    rec=(up.shift(1,fill_value=False)&up.shift(2,fill_value=False)).to_numpy()
    r5=np.zeros_like(cl);r5[6:]=cl[5:-1]/cl[:-6]-1.
    def gate(pair):
        ids=np.column_stack([ix.get_indexer(pair[k].ffill()) for k in pair.columns])
        vals=r5[np.arange(len(days))[:,None],ids]
        return 2*(rec&(ids>=0).all(1)&(vals.sum(1)>0))
    f7=pd.read_csv(f'rebuild/{m}F7.csv',index_col='date',parse_dates=True)[['a','b']].reindex(days,method='ffill')
    org=q['cooldown_rule'].copy()
    print('scarti F7',m,(org!=gate(f7)).sum(),flush=True)
    assert (org[mo[27]:]==gate(f7)[mo[27]:]).all()
    pairs=pd.read_csv(base/f'{m}_coppie.csv',parse_dates=['data'])
    rules={};lib={};series={};names=pd.read_csv(base/f'{m}_interni.csv').strategia.unique().tolist()
    targets=np.load(base/f'{m}_obiettivi.npz')
    def simulate(g,start):
        ids,w,mode,br,cap,shock,rule=g;q['cooldown_rule'][:]=rule
        dist=np.where(br[:,None],q['dist'],.055)
        return conto.simula(m,ids,w,mode,dist,cap,start,len(days)-1,intere=1,slip=10,shock=shock)[0]
    for key in names:
        pair=pairs[pairs.modello==key].set_index('data')[['primo','secondo']].reindex(days,method='ffill')
        rule=gate(pair) if key.startswith('R') else org
        g=tuple(targets[key+'_'+k] for k in ['ids','weights','mode','brake','cap','shock'])+(rule,)
        lib[key]=g
        series[key]=simulate(g,mo[27])
    sel=pd.read_csv(base/f'{m}_scelte.csv')
    chosen={'Locale':[],'Esteso':[]}
    for b in range(48,82):
        vs={k:v[:1+mo[b-1]-mo[27]] for k,v in series.items()}
        dds={k:(1-v/np.maximum.accumulate(v)).max() for k,v in vs.items()}
        for s,n in [('Locale',9),('Esteso',13)]:
            keys=[k for k in names[:n] if dds[k]<=dds['R10_UNICA']+1e-12]
            chosen[s].append(max(keys,key=lambda k:vs[k][-1]))
    for key,pool in {'R10_UNICA':['R10_UNICA']*34,**chosen}.items():
        picks=np.clip(np.searchsorted(mo[48:],np.arange(len(days)),side='right')-1,0,33)
        g=tuple(np.stack([lib[k][j] for k in pool])[picks,np.arange(len(days))] for j in range(7))
        y=simulate(g,mo[48])
        changed=sum(a!=b for a,b in zip(pool,sel[sel.selettore==key].scelta))
        print(m,key,changed,100*((y[-1]/10000)**(365.2425/(days[-1]-days[mo[48]]).days)-1),100*(1-y/np.maximum.accumulate(y)).max(),flush=True)
    q['cooldown_rule'][:]=org
for area in ['TR','USA','EU']:sensitivity(area)
