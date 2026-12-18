from pathlib import Path
import pandas as pd,numpy as np,hashlib
Z=Path('et152')
def rd(p):return pd.read_csv(p,float_precision='round_trip')
def write(f,n):f.to_csv(Z/(n+'.csv'),index=False,float_format='%.15g')
def make():
    f=pd.concat([rd(p) for p in sorted(Path('et119/out').glob('forecast*.gz'))],ignore_index=True)
    b=rd('et132/b/orders.csv.gz').set_index('row');o=rd('et132/lock/orders.csv.gz').set_index('row')
    f=f.loc[b.index,['market','date','ticker','family_id']].join(b[['R']]).join(o[['ORIG']])
    orig=rd('et127/out/plans.csv').query("rule=='OO'").set_index(['market','date'])
    history=rd('et151/lock.csv').set_index('m');rows=[];plans=[]
    for m in ['USA','EU','TR']:
        d=np.load('et148/'+m+'_daily.npz');a,j=np.nonzero(d['valid']&(d['fam']>=0))
        v=np.load('et151/'+m+'_scores.npy');assert hashlib.sha256(v).hexdigest()==history.loc[m,'digest']
        reg=pd.Index(d['tick']);dates=pd.Index(d['day'])
        for dt,g in f[(f.market==m)&(f.date>='2024')].groupby('date'):
            t=dates.get_loc(dt)-1;assert dates[t]<dt and dt>orig.loc[(m,dt),'last']
            ids=reg.get_indexer(g.ticker);assert min(ids)>=0
            sl=a==t
            s=pd.DataFrame(v[sl][:,[0,4]],index=j[sl],columns=['mag','up']).reindex(ids)
            s.index=g.index;g=g.join(s).sort_values('R');g['prior']=dates[t]
            g['net']=g.mag*(2*g.up-1)
            rows.append(g);z=g.iloc[:20].copy()
            def rank(x):return ((x.rank()-.5)/x.count()).fillna(.5)
            z['C']=.75*rank(-z.ORIG)+.25*rank(z.mag)
            z['sign']=.75*rank(-z.ORIG)+.25*rank(z.net)
            z['block']=(z.mag.rank(ascending=False)<=5)&(z.up<.5)
            for name,sub in [('ORIG',g.sort_values('ORIG')),('I2',z.iloc[:10].sort_values('ORIG')),('I20',z.sort_values('ORIG')),('C',z.sort_values(['C','ORIG'],ascending=[False,True])),('Sign',z.sort_values(['sign','ORIG'],ascending=[False,True]))]:
                u,w=sub.iloc[:2].ticker
                if name=='ORIG':assert [u,w]==orig.loc[(m,dt),['a','b']].tolist()
                for factor in ([1,.5,0] if name in ['I20','C'] else [1]):
                    scale=np.ones(2)
                    if factor!=1:scale[sub.iloc[:2].block.values]=factor
                    label=name if factor==1 else name+('half' if factor else 'skip')
                    plans.append([m,dt,label,u,w,*scale,.5,False])
    p=pd.DataFrame(plans,columns='market date rule a b wa wb mv fallback'.split())
    assert len(p)==918 and (p.a!=p.b).all()
    write(p,'plans');write(pd.concat(rows),'forecasts')
if __name__=='__main__':make()
