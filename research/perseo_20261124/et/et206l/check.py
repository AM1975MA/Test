"""Audit the recorded LEAN portfolio and actual fills against ET206."""
from pathlib import Path
from datetime import datetime,timezone
import json, math, re, sys
import pandas as pd
import numpy as np
R=Path('results206')
ref=pd.read_csv(R/'python.csv')
assert len(ref)==ref.tag.nunique()==127
rows=[]
for x in ref.itertuples():
    t=x.tag
    log=R/'logs'/t
    if '--partial' in sys.argv and not (log/'Perseo206-log.txt').exists():continue
    print(t,flush=True)
    ls=(log/'Perseo206-log.txt').read_text().split('ET206_OK ')[-1].split()
    assert ls[:2]==[t,'1742']
    end,cagr,dd=map(float,ls[2:5])
    def pair(s):return [pd.read_csv(R/k/(t+s),float_precision='round_trip') for k in ('py','lean')]
    a,b=pair('.csv')
    assert a.date.equals(b.date) and len(b)==1742 and b.date.is_unique and b.date.is_monotonic_increasing
    assert b.nav[0]==10000 and abs(end-b.nav.iloc[-1])<1e-6
    assert abs((end/10000)**(365.2425/(pd.Timestamp(b.date.iloc[-1])-pd.Timestamp(b.date[0])).days)*100-100-cagr)<1e-7
    fail=100*(1-b.nav/b.nav.cummax())
    k=fail.idxmax()
    assert abs(fail[k]-dd)<1e-7
    naverr=abs(a.nav-b.nav).max()
    casherr=abs(a.cash-b.cash).max()
    f,g=pair('.fills')
    assert len(g)==len(f)==x.ordini and g.stop.sum()==x.stop
    same=all(f[col].equals(g[col]) for col in ['day','id','isin','stop'])
    err={col:abs(f[col]-g[col]).max() for col in ['price','quantity','fee']}
    ok=same and max(err.values())<.00001 and naverr<.01 and casherr<.01 and abs(dd-x.calo)<.0001 and abs(cagr-x.cagr)<.0001
    original_tie=x.modello=='X' and x.attr=='std' and x.mask in range(2,16,2)
    if not ok:
        print("DIVERGENZA",t,naverr,casherr,same)
        assert original_tie,(t,naverr,casherr)
    if not same:err={k:np.nan for k in err}
    ev=json.loads((log/'Perseo206-order-events.json').read_text())
    assert all(v['status'] in ['submitted','filled'] for v in ev)
    fills=[e for e in ev if e['status']=='filled']
    assert len(fills)==len(g)
    for r,e in zip(g.itertuples(),fills):
        assert datetime.fromtimestamp(e['time'],timezone.utc).date().isoformat()==b.date[r.day]
        assert e['symbolValue']==r.isin and e['fillPriceCurrency']=='EUR'
        assert abs(e['fillQuantity']-r.quantity)<1e-7 and abs(e['fillPrice']-r.price)<1e-7
        assert abs(e.get('orderFeeAmount',0)-r.fee)<1e-7
    msg=(log/'run.log').read_text()
    assert 'ERROR::' not in msg and 'Exiting Lean' in msg
    native=lambda s:float(re.search('STATISTICS:: '+s+r' ([0-9.-]+)%',msg)[1])
    rows.append(dict(tag=t,esito="OK" if ok else "DIVERGENZA",modello=x.modello,mask=x.mask,attr=x.attr,python_cagr=x.cagr,lean_cagr=cagr,
        python_dd=x.calo,lean_dd=dd,picco=b.date[b.nav[:k+1].idxmax()],minimo=b.date[k],
        python_eur=x.finale,lean_eur=end,media_investita=x.esposizione,ordini=len(g),stop=g.stop.sum(),
        costi=g.fee.sum(),dividendi=b.dividends.iloc[-1],eccedenze=x.eccedenze,
        max_nav=naverr,max_cash=casherr,max_quantita=err['quantity'],max_prezzo=err['price'],max_costo=err['fee'],
        delta_cagr=cagr-x.cagr,delta_dd=dd-x.calo,lean_standard_cagr=native('Compounding Annual Return'),lean_standard_dd=native('Drawdown')))
df=pd.DataFrame(rows)
if '--partial' in sys.argv:sys.exit(0)
assert (df.lean_standard_cagr-100*(((df.lean_eur-df.dividendi)/10000)**(365/2496.5)-1)).abs().max()<.000501
df.to_csv(R/'confronto.csv',index=False)
names={1:'Quote intere',2:'Margine 5%',4:'Acquisti 1%',8:'Extra vendita 50 pb'}
attr=[]
for model in ['U-A','UNICA','X']:
    v=df.query("modello==@model and attr in ['std','stable'] and esito=='OK'").drop_duplicates("mask",keep="last").set_index('mask')
    assert len(v)==17
    for metric in ['lean_cagr','lean_dd']:
        a=v[metric]
        for mask in [3,15]:
            bits=[b for b in names if mask&b]
            n=len(bits)
            phi=[sum((a[m|b]-a[m])/(n*math.comb(n-1,m.bit_count())) for m in range(mask+1) if not m&b) for b in bits]
            assert abs(sum(phi)-a[mask]+a[0])<1e-9
            attr.append([model,metric,mask,'Barre e dividendi',a[0]-a[-1],np.nan])
            for b,d in zip(bits,phi):attr.append([model,metric,mask,names[b],d,a[mask]-a[mask-b]])
pd.DataFrame(attr,columns=['modello','metrica','mask','fattore','shapley_pp','con_meno_senza_pp']).to_csv(R/'attribuzione.csv',index=False)
print('Totali',len(df),len(df)*1742,df.ordini.sum())
print(df.groupby('esito').ordini.agg(['count','sum']))
df=df.query("esito=='OK'")
print(df[['max_nav','max_cash','max_quantita','max_prezzo','max_costo','delta_cagr','delta_dd']].abs().max())
