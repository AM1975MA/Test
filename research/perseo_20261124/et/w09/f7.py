from pathlib import Path
import numpy as np,pandas as pd,sys
F=Path('orig/Perseo_F29/frozen').resolve()
sys.path.insert(0,str(F))
import regenerate_f7 as r
s=r.syn;u=r.native
p=pd.read_pickle('rebuild/full/pairs.pkl')
prefix=pd.read_pickle('rebuild/prefix/pairs.pkl')
cols=['market','date','known','a','b','active','pr','pd']
pd.testing.assert_frame_equal(p.loc[p.date<=s.CUT,cols].reset_index(drop=True),prefix[cols],atol=1.e-10,rtol=0)
def select(p,cut):
 x=s.calibrate(s.proposals(p,cut))
 assert (x.last_maturity.isna()|(x.last_maturity<x.date.dt.to_period('M').dt.start_time)).all()
 return s.choose(x,cut)[0],x
plans,x=select(p,s.END)
x.to_csv('rebuild/cal.csv',index=False)
for date in [s.CUT,s.CUT2,pd.Timestamp('2026-02-02')]:
 h=prefix.copy() if date==s.CUT else p[p.date<=date].copy()
 h.loc[h.end>date,['y','dd']]=np.nan
 z,y=select(h,date)
 for m in s.M:
    for arm in s.ARMS:pd.testing.assert_frame_equal(plans[m][arm].loc[:date],z[m][arm],check_dtype=False)
 print(date,len(y),'ok',flush=True)
macro=u.market.macro(Path('archive'),u.CACHE)
old=pd.read_csv(F/'macro.csv',index_col=0,parse_dates=True)
print('macro',abs(macro-old).max())
rows=[]
for m in s.M:
 base,op,cl=u.reconstruct(m)
 v,g=s.native_variants(m,{'F7':plans[m]['CAL_MEAN_DD0']},base,op,cl)
 a=v['F7'];ref=pd.read_csv(F/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date')
 pd.testing.assert_frame_equal(a[ref.columns],ref,check_dtype=False,atol=1e-10,rtol=1e-10)
 a.to_csv('rebuild/'+m+'F7.csv')
 print(m,'F7',len(a),g.get('status',pd.Series(dtype=str)).value_counts().to_dict(),flush=True)
 pack=u.prepare(m,a,macro)
 q=pack.q
 z=np.load('D2/tmp/prices_'+m+'.npz')
 result={}
 for c in ['ud1','uneg','recovery','cooldown_rule','g','risk_mode']:
    b=z['g7' if c=='g' else c]
    result[c]=np.sum(~np.isclose(q[c],b,atol=1.e-12,rtol=0))
 print('risk',m,result,flush=True)
 np.savez('rebuild/'+m+'risk.npz',**{k:q[k] for k in result})
 t=x[(x.market==m)&(x.kind=='DD0')]
 rows.append(dict(area=m,formazioni=len(a),proposte=len(t),calibrate=t.calibrated.sum(),sostituzioni=(a.a.fillna('')!=base.a.fillna('')).sum()+(a.b.fillna('')!=base.b.fillna('')).sum(),**result))
pd.DataFrame(rows).to_csv('W09/f7.csv',index=False)
