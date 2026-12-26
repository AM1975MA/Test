from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
from scipy.optimize import minimize
out=Path('W09');F=Path('orig/Perseo_F29/frozen').resolve()
sys.path.insert(0,str(F/'project/u92'))
def mod(path,src):
 env={'__name__':'restore','__file__':str(path)}
 exec(src,env)
 return env
s=(F/'m5/build.py').read_text().replace("ROOT/'m2_work/corrette'","ROOT/'corrette'").replace('for h in [21]:','for h in H:').replace('training.append(', 'if h==21:training.append(')
e=mod(F/'m5/build.py',s);e['ROOT']=F
span=sys.argv[1]
dst=Path('rebuild')/span;dst.mkdir(exist_ok=True,parents=True)
cut=e['END'] if span=='full' else e['CUT']
import pickle
def extract(m):
 assert hashlib.file_digest(open(F/f'corrette/{m}.npz','rb'),'sha256').hexdigest()==e['BAR_HASH'][m]
 g,p,c,cal,a,t=e['extract'](m,cut)
 assert (p.known<p.date).all() and (g.maturity>g.date).all()
 with open(dst/(m+'.pickle'),'wb') as f:pickle.dump((g,p,cal,t),f)
if len(sys.argv)>2:extract(sys.argv[2]);quit()
parts=[pickle.load(open(dst/(m+'.pickle'),'rb')) for m in e['M']]
for i,k in enumerate(['statistics','evaluation','calendar']):
 pd.concat([p[i] for p in parts],ignore_index=True).to_pickle(dst/(k+'_'+span+'.pkl'))
s=Path('m4/m4.py').read_text().replace('import replay_m2 as native','')
env=mod(Path('m4/m4.py'),s);env['OUT']=dst
r,t,c=env['fits'](span)
assert (pd.to_datetime(c.last_maturity)<pd.to_datetime(c.month)).all()
print('M4',len(c),flush=True)
k='D_H21_M6_R12'
for name,tab in [('return',r),('top',t)]:
 old=pd.read_pickle('m4/results/predictions_'+name+'_full.pkl')
 old=old[old.date<=cut].reset_index(drop=True)
 pd.testing.assert_frame_equal(old[env['K']],tab[env['K']])
 np.testing.assert_allclose(old[env['ARMS']],tab[env['ARMS']],atol=1.e-10,rtol=0)
 tab.to_pickle(dst/(name+'.pkl'))
# M5, termine di log-verosimiglianza LIST esatto sulle coppie. Nessun termine di utilità o di costo.
X=[];Y=[];rows=[]
for m,d,mat,weekly,x,y,held in sorted(sum([p[3] for p in parts],[]),key=lambda v:v[:2]):
 v=np.sort(y)[-2];z=(y>v).astype(float);eq=y==v;z[eq]=(2-z.sum())/eq.sum()
 rows.append((m,d,d.to_period('M'),mat,len(x)));X.append(x-x.mean(0));Y.append(z)
meta=pd.DataFrame(rows,columns=['market','date','month','maturity','n'])
cal=pd.read_pickle(dst/f'calendar_{span}.pkl').query('h==21').groupby('origin_month').last_possible_maturity.agg(lambda v:v.max() if len(v)==3 and v.notna().all() else pd.NaT).dropna()
cal.index=pd.PeriodIndex(cal.index,freq='M')
st=pd.read_pickle(dst/f'statistics_{span}.pkl').query('h==21');st['month']=pd.PeriodIndex(st.origin_month,freq='M')
for a in [st,st[st.weekly],st[st.monthly]]:
 good=a.groupby('month').market.nunique();cal=cal[cal.index.isin(good[good==3].index)]
ev=pd.read_pickle(dst/f'evaluation_{span}.pkl').sort_values(env['K']).reset_index(drop=True);ev['D_LIST']=np.nan
coef=[]
for mon,g in ev.groupby(ev.date.dt.to_period('M')):
 a=cal[cal.lt(mon.start_time)]
 if not len(a):continue
 ms=pd.period_range(a.index[-1]-5,a.index[-1],freq='M')
 if not set(ms)<=set(a.index):continue
 tr=meta[meta.month.isin(ms)];assert tr.maturity.max()<mon.start_time
 wt=1/tr.groupby(['market','month']).date.transform('size').values/18
 x=np.vstack([X[i] for i in tr.index]);y=np.concatenate([Y[i] for i in tr.index])
 gidx=np.repeat(np.arange(len(tr)),tr.n);starts=np.r_[0,tr.n.cumsum().values[:-1]]
 def fun(b):
    h=x@b;s=np.maximum.reduceat(h,starts);w=np.exp(h-s[gidx]);sm=np.add.reduceat(w,starts)
    norm=(sm**2-np.add.reduceat(w*w,starts))*.5
    grad=w*(sm[gidx]-w)/norm[gidx]-y
    return .5/12*(b@b)+wt@(np.log(norm)+2*s-np.add.reduceat(h*y,starts)),b/12+x.T@(grad*wt[gidx])
 sol=minimize(fun,np.zeros(5),jac=True,method='L-BFGS-B',options=dict(maxiter=60,ftol=1.e-10,gtol=1.e-6,maxls=40));assert sol.success
 cols=e['C'];ev.loc[g.index,'D_LIST']=(g[cols].values-g.groupby(['market','date'])[cols].transform('mean').values)@sol.x
 coef.append([mon,tr.maturity.max(),len(tr)])
old=pd.read_pickle(F/'m5/results/predictions_full.pkl');old=old[old.date<=cut].reset_index(drop=True)
print('M5',len(coef),len(ev),(old.D_LIST-ev.D_LIST).abs().max(),flush=True)
pd.testing.assert_frame_equal(old[env['K']],ev[env['K']])
np.testing.assert_allclose(old.D_LIST,ev.D_LIST,atol=1.e-9,rtol=0)
ev.to_pickle(dst/'m5.pkl')
pd.DataFrame(coef,columns='mese ultima origini'.split()).to_csv(out/('list_'+span+'.csv'),index=False)
c[['month','arm','last_maturity','origins']].to_csv(out/('ridge_'+span+'.csv.gz'),index=False)
