"""Read-only reconciliation of published aggregates, no fit or new forecast.
Run python3 docs/perseo/riesame-20261218/verifica.py from the repository root.
"""
from pathlib import Path
import csv, hashlib, statistics
BASE=Path('research/perseo_20261124/et')
def read(p):
    data=(BASE/p).read_bytes()
    manifest=p.split('/')[0]+('/second.sha256' if '/lock/' in p else '/outputs.sha256')
    assert hashlib.sha256(data).hexdigest()+'  '+p in (BASE/manifest).read_text().splitlines(),p
    return list(csv.DictReader(data.decode('utf-8-sig').splitlines()))
top,monthly,ap,per=[read('et119/out/'+k+'.csv') for k in ['top','top_months','scores','predictive_months']]
orders=read('et130/lock/scelte.csv')
scores,diag,variants,totals=[read('et130/out/'+k+'.csv') for k in ['modelli','diagnosi','varianti','sintesi']]
def only(rows,**filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]
def one(rows,**filters):
    r,=only(rows,**filters)
    return r
def avg(rows,col):
    return statistics.mean(float(r[col]) for r in rows if r[col])
for m in ['USA','EU','TR']:
    print(m)
    for yr in [2022,2024]:
        target=one(ap,market=m,start=yr,universe='rep')
        items=[r for r in only(per,market=m,universe='rep') if r['month']>=str(yr)]
        for col in ['auc','auc_orig','auc_vol','ap','ap_orig','ap_vol']:
            assert abs(float(target[col])-avg(items,col))<1e-12
        if yr==2024:print('AP months, ORIG, vol, ET90',sum(bool(r['ap']) for r in items),*[round(avg(items,c),6) for c in ('ap_orig','ap_vol','ap')])
        for method in ['orig','vol','model']:
            for k in [2,10]:
                key=dict(market=m,universe='rep',method=method,k=k)
                r=one(top,start=yr,**key)
                t=[x for x in only(monthly,**key) if x['month']>=str(yr)]
                assert len(t)==len(set(a['month'] for a in t))==int(r['months'])
                for c in ['n','up','down']:
                    assert int(r[c])==sum(int(x[c]) for x in t)
                if yr==2024:print(method,k,'observed/up/down',r['n'],r['up'],r['down'])
    for layer in ['L07','L08']:
        pool=only(scores,layer=layer,market=m)
        chosen={}
        for r in pool:
            q,=[x for x in only(orders,market=m,layer=layer) if x['date'][:7]==r['month']]
            assert q['last']<q['cut']<=q['date']
            a=q['selected']
            chosen[a]=chosen.get(a,0)+1
        check=one(totals,market=m,layer=layer)
        assert len(pool)==int(check['months'])
        assert all(abs(avg(pool,k)-float(check[k]))<1e-8 for k in ('ref','new','simple'))
        for x in only(variants,market=m,period='verifica',layer=layer):
            assert int(x['selected'])==chosen.get(x['model'],0)
        print(layer,len(pool),chosen)
        if layer=='L08' and m=='EU':
            change=[x for x in only(diag,item='replaced10',market=m) if float(x['new'])>0]
            assert len(change)==1 and change[0]['month']=='2026-10' and int(change[0]['new'])==3
            assert [(r['month'],float(r['ref']),float(r['new'])) for r in pool if r['ref']!=r['new']]==[('2026-10',40.,20.)]
print('OK')
