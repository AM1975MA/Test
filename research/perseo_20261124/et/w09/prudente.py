"""Diagnosi successiva al controllo delle barre. Congelati gli obiettivi."""
from pathlib import Path
src=Path('W09/account.py').read_text()
exec(src[:src.index('pred=model.train')])
goals=np.load('../W08/obiettivi.npz');oldnp=np.load('../W08/nav.npz')
logs=[]
for m in ['TR','EU','USA']:
 z=model.market(m);n=z.n
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 for case in ['N1','dic23','ott25','mar26','senza_volume','combinato','barre','trailing','distanze','mercato','tutto']:
    q=readq(m,'d2')
    raw=readq(m,'risk')
    for field in {'barre':['O','L','C','PC','observed','low_observed','gap'],'trailing':['width','recover'],'distanze':['dist'],'mercato':['ud1','uneg','g','recovery','cooldown_rule']}.get(case,[]):q[field]=raw[field]
    if case=='tutto': q=raw
    if case in ['N1','combinato']:
        ev=pd.read_csv('prova/data/d_n1.csv').query('market==@m')
        for r in ev.itertuples():
            i=z.days.get_loc(r.date);j=pd.Index(q['tickers']).get_loc(r.ticker)
            assert r.verified and abs(q['O'][i,j]-r.open_base)<1.e-7
            q['O'][i,j]=r.open_same_scale
    if case in ['senza_volume','combinato']:
        with np.load(R/'corrected'/(m+'.npz')) as bars:
            vol=bars['volume'][pd.DatetimeIndex(bars['dates']).get_indexer(z.days)]
            q['observed'][:,:-2]&=vol>0
    if case in ['dic23','ott25','mar26']:
        d={'dic23':'2023-12','ott25':'2025-10','mar26':'2026-03'}[case]
        use=z.days.strftime('%Y-%m')==d
        for c in ('O','L','C','PC','observed','low_observed','gap','g','ud1','uneg','cooldown_rule','recovery','dist'):q[c][use]=raw[c][use]
    z.q=q;z.book=broker.Broker(q,q['bm'].item())
    for key in ['E0414','S11']:
        rec=co.recipes[key];t=model.path(m,0,rec.typ)
        ids,w=[goals[m+'_'+key+'_'+nm].copy() for nm in ['ids','weights']]
        for lag in [0,1]:
            _,nav,_,fills=co.compute(z,t,key,0,ids,w,2*lag,np.zeros(n,np.int32),plan,buf,arr)
            err=co.check(z,key,0,2*lag,fills,nav,None)
            for start,count in [(0,82),(z.days.searchsorted('2024-01-01'),34)]:
                v=nav[start:];years=(z.days[-1]-z.days[start]).days/365.2425
                c=100*((v[-1]/v[0])**(1/years)-1);dd=100*(1-v/np.maximum.accumulate(v)).max()
                logs.append([m,key,case,lag,count,c,dd,v[-1],len(fills),err[1]])
    print(m,case,flush=True)
pd.DataFrame(logs,columns='area modello scenario ritardo mesi CAGR DD finale ordini err_nav'.split()).to_csv(B/'prudente.csv',index=False)
