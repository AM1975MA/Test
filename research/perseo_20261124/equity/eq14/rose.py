"""Verifica esplorativa sui 90 panieri. Fonte USA fissa, ricalcolo delle alternative locali per ogni maschera."""
from pathlib import Path
exec(Path('eq14/ampio.py').read_text().split('for m in M:')[0])
m='TR';raw=arrays(m);names=pd.Index(raw['names']);c=pd.DataFrame(raw['close'],columns=names,index=pd.DatetimeIndex(raw['dates']))
u=arrays('USA');small=pd.DataFrame(u['close'],columns=u['names'],index=pd.DatetimeIndex(u['dates']))
sm=pd.read_csv(T/'equivalentiUSA.csv',index_col='formazione')
dates=pd.read_csv(T/'equivalentiTR.csv',parse_dates=['formazione']).formazione
mm=np.load('esecuzione/C/segnali.npz')['masks']
res={k:np.empty((91,82,2),dtype=int) for k in ['HL','HP','H149']}
for j,d in enumerate(dates):
 mo=str(d)[:7];ids=rc[m][mo];s=usa.loc[usa.date.str[:7]==mo].head(2)
 h=c[c.index<d].tail(400)
 alts=[ids[mask[ids]] for mask in mm]
 for b,a in enumerate(alts):res['HL'][b,j]=a[:2]
 for label,frame,ls in [('H149',past,s.ticker.tolist()),('HP',small,sm.loc[sm.index.str[:7]==mo,['loc1','loc2']].iloc[0].tolist())]:
  pick=np.full((91,2),-1)
  if pd.Timestamp(s[['score_date','known']].max().max())<d:
   _,e=tracking(h,frame[frame.index<d].tail(400),m,d,ls,names.isin(names[ids]))
   for i in [0,1]:
    err=e['err'+str(i)].fillna(np.inf).to_numpy();rho=e['proxycorr'+str(i)].to_numpy()
    a=np.where(mm,err,np.inf);pos=np.argmin(a,1)
    ok=(err[pos]<=.75)&(rho[pos]>=.75)&((a==err[pos,None]).sum(1)==1)
    pick[ok,i]=pos[ok]
  for b,alt in enumerate(alts):
   row=pick[b]
   for i in [0,1]:
    if row[i]<0 or row[i]==row[1-i]:row[i]=alt[i] if alt[i]!=row[1-i] else next(t for t in alt if t!=row[1-i])
  res[label][:,j]=pick
for k,a in res.items():
 ref=np.load(T/'autoTR.npz' if k=='H149' else T/'storicoTR.npz')[k]
 np.testing.assert_array_equal(a[-1],ref)
np.savez(T/'rose.npz',**res)
code=Path('eq14/conti.py').read_text().split("if __name__")[0]
code=code.replace("if auto!=(k in ['AL','AP','H149']):continue","if k not in res:continue").replace("else:a=vs[None]","else:a=res[k]").replace("else range(91)","else range(90)")
env=dict(res=res)
exec(code,env)
df=env['prudente']()
assert len(df)==1080
df.to_csv(Path('eq14')/'rose.csv',index=False,float_format='%.12g')
