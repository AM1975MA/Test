from modello import *
from paths19 import PANELS,CTX
src=Path('scores19.py').read_text();exec(src[src.index('sys.path.insert'):src.index('def verify_objective')])
cm.setup=setup_top2
keys=KEYS
regions=['EU','USA','TR']
if 'pre' in sys.argv:
 def saved(m,y):
  p=load(Path(f'results/fits/{m}_{y}/PREDICTIONS.pkl'))
  return p[p.market.eq(m) | ((y<2021)&p.market.eq('TR'))]
 local=pd.concat([saved(m,y) for m in regions for y in range(2019,2027) if m!='TR' or y>=2021]).groupby(keys,as_index=False).mean()
else:local=pd.concat([load(P/f'{m}.pkl') for m in regions],ignore_index=True)
tr=np.load(DATA/'TR1846_OHLCV.npz')
def read(f):
 if Path(f).name=='TR_BENCH.pkl':return pd.Series(tr['C'][:,int(tr['benchmark'])],index=pd.DatetimeIndex(tr['dates'])).dropna()
 return load(f)
import textwrap
predictions={'LOCAL':local}
body=textwrap.dedent(src[src.index('    labels='):src.index('    pd.DataFrame(decisions)')]).replace('pd.read_pickle','read')
exec(body)
Q=P/'prova' if 'pre' in sys.argv else P;Q.mkdir(exist_ok=True)
pd.DataFrame(decisions).to_csv(Q/'decisioni.csv',index=False)
d=pd.concat(scored,ignore_index=True)
d=d[d.market.isin(['TR','EU'])].drop(columns=['candidate','forward21'])
d.to_csv(Q/'locali.csv.gz',index=False)
ref=pd.read_csv('PERSEO_U40/inputs/LOCAL_SCORES.csv.gz',parse_dates=['signal_date'])
q=d.merge(ref,on=KEYS,validate='1:1',how='outer',indicator=True)
assert q._merge.eq('both').all()
q['delta']=abs(q.score_x-q.score_y)
q['differenze']=q.delta.gt(1e-10)
q['rango']=(q.groupby(KEYS[:2]).score_x.rank(method='max',ascending=False)!=q.groupby(KEYS[:2]).score_y.rank(method='max',ascending=False))
summary=q.groupby(KEYS[:2]).agg(n=('delta','size'),errore=('delta','max'),scarti=('differenze','sum'),ranghi=('rango','sum')).reset_index()
summary.to_csv(Q/'parita.csv',index=False)
print(summary.groupby('market').agg({'n':'sum','errore':'max','scarti':'sum','ranghi':'sum'}))
print(summary[summary.scarti>0].head(4))
pd.DataFrame([{**{k:v for k,v in a.items() if k not in ('groups','model')},**a['groups']} for a in fits]).to_csv(Q/'fit_contesto.csv',index=False)
for a in fits:assert not a['max_exit'] or a['max_exit']<a['cutoff']
