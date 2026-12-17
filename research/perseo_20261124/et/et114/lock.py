"""ET114–117. Freeze decisions before reading their outcomes."""
from pathlib import Path
import pandas as pd,numpy as np,gzip
H=Path(__file__).resolve().parent
O=H/'out'
O.mkdir(exist_ok=True)
K=['market','date']
ID=K+['side']
markets=['USA','EU','TR']
def read(n,name):
    return pd.read_csv(H.parent/f'et{n}/out'/name,float_precision='round_trip')
def put(x,k):
    b=pd.DataFrame(x).to_csv(index=False,float_format='%.17g')
    if k.startswith(('nav_','orders_','choices_')):
        (O/(k+'.csv.gz')).write_bytes(gzip.compress(b.encode(),mtime=0))
    else:(O/(k+'.csv')).write_text(b)
def get(k):return read(114,k+'.csv')
def build():
    p=read(102,'plans.csv')
    a=read(96,'predictions.csv')
    h=read(99,'held.csv')
    assert (h.last_price<h.date).all() and (h.latest_train<h.cut).all() and (h['last'].dropna()<h.cut[h['last'].notna()]).all()
    assert (p.last_label<p.cut).all() and (p.cut<=p.date).all() and (p.last_price<p.date).all()
    p=p.merge(a[ID+['buy','sell','pred_give','pred_add','pred_loss','pred_avoid']],on=ID+['buy','sell'],validate='1:1')
    p=p.merge(h[K+['ticker','cal_up','freq_up','raw_up','fallback','cut']].rename(columns={'ticker':'sell'}),on=K+['sell','cut'],validate='1:1')
    assert len(p)==174 and p.allowed.sum()==167 and p.S.ne(0).sum()==52
    assert (p.loc[p.allowed,'buy0']>p.loc[p.allowed,'sell0']).all()
    x=read(96,'inputs.csv').query("share>0 and reason=='ok'")
    y=read(96,'targets.csv').query("scope=='native' and valid")
    hist=x.merge(y[ID+['give','add','end']],on=ID,validate='1:1')
    assert (hist.date<hist.end).all()
    rows=[]
    for m in markets:
        prev=[]
        for t in p[p.market==m].sort_values('date').itertuples():
            z=hist[(hist.market==m)&(hist.end<t.cut)]
            assert len(z)>=12 and z.end.max()<t.cut
            f=t.margin/(t.margin+t.sigma/np.sqrt(12)) if t.S else 0.
            assert 0<=f<=1 and bool(t.S)==bool(f)
            rows.append(dict(market=m,date=t.date,mean_give=(z.give/z.amount).mean()*t.amount,
                mean_add=(z['add']/z.amount).mean()*t.amount,train_count=len(z),train_end=z.end.max(),
                D=t.S*f,P=t.S*(np.mean(prev) if prev else .5),H=t.S*.5))
            if t.S:prev.append(f)
    return p.merge(pd.DataFrame(rows),on=K,validate='1:1')
if __name__=='__main__':
    a=build()
    put(a,'plans')
    print(a.groupby('market')[['S','D','P','H']].agg(lambda s:s.abs().sum()))
