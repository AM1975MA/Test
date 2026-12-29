"""Verifica degli archivi U92 e delle due catture OLC100. Eseguire in cartella di lavoro separata."""
import sys,json,hashlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np,pandas as pd
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
out.mkdir(exist_ok=True,parents=True)
z=a/'inputs/Perseo_F29/frozen'
sys.path[:0]=[str(z/'project'/k) for k in ('u92','u109')]
import bars,quotazioni
d=Path('base92');f=Path('base109');u=Path('donatori04')
u.mkdir(exist_ok=True)
for key,(name,digest) in bars.INPUT.items():
    source=next(source for p in (inputs,a/'donatori') for source in p.rglob(name))
    with source.open('rb') as h:assert hashlib.file_digest(h,'sha256').hexdigest()==digest
    if not (u/name).exists():(u/name).symlink_to(source)
with ZipFile(u/bars.INPUT['tail'][0]) as x,ZipFile(u/bars.INPUT['overlap'][0]) as y:
    rows=[]
    for m in ['EU','USA']:
        A=json.loads(x.read('SUMMARY.json'));B=json.loads(y.read('SUMMARY.json'))
        keys=[key for key in x.namelist() if key.startswith(f'quotes/{m}_')]
        assert keys and set(keys)=={k for k in y.namelist() if k.startswith(f'quotes/{m}_')}
        assert A['completed_at_utc']<B['captured_at_utc']
        left,right=[pd.concat([pd.read_csv(j.open(k),float_precision='round_trip') for k in keys]).set_index(['date','ticker']).sort_index() for j in (x,y)]
        assert left.index.is_unique and left.index.equals(right.index)
        for group,fs in [('grezzi',['Open','High','Low','Close','Volume']),('rettificati',['adj_open','adj_close','adj_high','adj_low','bridge_scale_only'])]:
            diff=((left[fs]!=right[fs])&~(left[fs].isna()&right[fs].isna())).any(axis=1)
            dates=diff.index.get_level_values('date')
            rows.append(dict(area=m,inizio_1_UTC=A['captured_at_utc'],fine_1_UTC=A['completed_at_utc'],inizio_2_UTC=B['captured_at_utc'],fine_2_UTC=B['completed_at_utc'],campi=group,serie=len(keys),righe=len(left),entro_2_novembre=sum(dates<='2026-11-02'),scarti=diff.sum(),scarti_entro_2_novembre=diff[dates<='2026-11-02'].sum(),primo_scarto=dates[diff].min() if diff.any() else ''))
    pd.DataFrame(rows).to_csv(out/'catture.csv',index=False)
bars.build(u,d)
quotazioni.restore(d,f)
rows=[]
for m in bars.MARKETS:
    with np.load(z/'corrette'/f'{m}.npz') as raw,np.load(d/f'{m}.npz') as before,np.load(f/f'{m}.npz') as got:
        for field in ('names','dates'):np.testing.assert_array_equal(raw[field],got[field])
        dates=pd.DatetimeIndex(got['dates']);names=got['names']
        for field in bars.FIELDS:
            orig,older,rebuilt=(k[field] for k in (raw,before,got))
            gap=lambda a,b:~((a==b)|(np.isnan(a)&np.isnan(b)))
            diff=gap(orig,rebuilt)
            adj=gap(older,rebuilt)
            change=adj&np.isfinite(older)
            add=adj&np.isnan(older)&np.isfinite(rebuilt)
            lag=(dates<'2024-12-03')[:,None]
            rows.append(dict(area=m,campo=field,strumenti=len(names),sedute=len(dates),validi=np.isfinite(orig).sum(),aggiunte=add.sum(),aggiunte_prima_estratto_U91=(lag&add).sum(),sostituzioni=change.sum(),scarti_f29=diff.sum(),prima_divergenza=dates[np.where(diff)[0][0]].date() if diff.any() else ''))
pd.DataFrame(rows).to_csv(out/'barre.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
assert not any(r['scarti_f29'] for r in rows)
