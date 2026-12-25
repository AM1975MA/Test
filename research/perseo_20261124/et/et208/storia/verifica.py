from ricostruisci import *
import multiprocessing as mp
t=get();book,cal=plans();end=pd.Timestamp('2026-11-02')
qa=[]
for method in ['U75','MOMENTUM_2020']:
 nav,o=compute(t,method,cal,book)
 ref=orders(method);keys=['date','kind','ticker']
 z=o.merge(ref,on=keys,how='outer',indicator=True,validate='1:1')
 for col in ['price','signed_notional','fee']:
  z['err_'+col]=abs(z[col+'_x']-z[col+'_y'])
 assert (z._merge=='both').all() and (z.opening_observed_x==z.opening_observed_y).all() and z.filter(regex='^err_').max().max()<1e-7
 for limit in [end,t[0].index[-1]]:
  x=z[z.date<=limit]
  qa.append(dict(metodo=method,limite=limit,n=len(x),stop=(x.kind=='STOP').sum(),**x.filter(regex='^err_').max().to_dict()))
 if method=='MOMENTUM_2020':z[z.date<=end].to_csv(R/'ordini_rigenerati.csv',index=False)
pd.DataFrame(qa).to_csv(R/'verifica_ordini.csv',index=False)
cal.to_csv(R/'momentum.csv')
def replay(arg):
 variant,k,alter=arg
 cut=pd.Timestamp(k)
 subset=t[0].index<=cut
 tt=(t[0][subset],t[1],*[f[subset] for f in t[2:6]],None)
 b,c=plans(cut,alter)
 _,oo=compute(tt,'MOMENTUM_2020',c,b)
 pd.testing.assert_frame_equal(oo,o[o.date<=cut],atol=1.e-7,rtol=0)
 if variant==2:oo=ref[ref.date<=cut]
 pp,m,a=run(tt,oo,c,cut,alter,variant)
 return pp,m,a
cases=[(2,end,False),(1,end,False),(0,end,False),(1,'2024-06-14',False),(1,'2025-06-30',False),(1,'2024-06-14',True),(1,'2025-06-30',True)]
for y in range(2020,2027):
 k=t[0].index[t[0].index.year==y][0]
 cases.append((1,k,False))
with mp.get_context('fork').Pool(3) as pool:
 ans=pool.map(replay,cases)
p,m,a=ans[0]
f=pd.read_csv(D/'tmp12/TR_109.csv',parse_dates=['date','known'])
pd.testing.assert_frame_equal(p[f.columns],f)
reg=pd.read_csv(P/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query("market=='TR' and date<'2026-11-02'")
assert (m.reg==(reg.a+'|'+reg.b).fillna('').values).all() and (m.date==reg.date.values).all()
aud=pd.read_csv(D/'tmp12/TR_audit.csv',parse_dates=['date','known']).query("method=='INTRAMESE'")
pd.testing.assert_frame_equal(a,aud[a.columns].reset_index(drop=True))
print('archivio',len(p),len(m),len(a))
a.to_csv(R/'revisioni.csv',index=False);m.to_csv(R/'regione.csv',index=False)
compare=[]
for j,(pp,mm,aa) in enumerate(ans):
 if pp.empty:
  assert (p.date<=pd.Timestamp(cases[j][1])).sum()==0
  compare.append(dict(version=cases[j][0],cut=cases[j][1],alter=cases[j][2],n=0,ordered=0,sets=0))
  continue
 base=p.iloc[:len(pp)]
 assert (base.date==pp.date).all() and (base.known==pp.known).all() and (pp.known<pp.date).all() and (pp.ranking<pp.formation).all() and (pp.roster<pp.formation).all()
 matching=(base.a==pp.a)&(base.b==pp.b)
 same=matching|((base.a==pp.b)&(base.b==pp.a))
 print(cases[j],len(pp),matching.sum(),same.sum())
 compare.append(dict(version=cases[j][0],cut=cases[j][1],alter=cases[j][2],n=len(pp),ordered=matching.sum(),sets=same.sum()))
 if j in [1,2]:
  variant='csv' if j==1 else 'full'
  p[variant+'_a']=pp.a;p[variant+'_b']=pp.b;p[variant+'_gap']=pp.gap
  print(p.loc[~matching,['date','known','a','b','gap',variant+'_gap']].head(12))
 if j>=3:pd.testing.assert_frame_equal(ans[1][0].iloc[:len(pp)],pp)
pd.DataFrame(compare).to_csv(R/'verifica_selezione.csv',index=False)
raw=np.load(F/'corrette/TR.npz');aa=np.load(D/'tmp12/autoTR.npz')
ac=pd.read_csv('eq12/A/fonti.csv',parse_dates=['piano','noto','segnale']).query("area=='TR'").reset_index(drop=True)
assert (ac.segnale<ac.piano).all() and (ac.noto<ac.piano).all()
ac[['AL1','AL2']]=raw['names'][aa['AL']];ac[['AP1','AP2']]=raw['names'][aa['AP']]
p['mese']=p.date.dt.to_period('M');ac['mese']=ac.piano.dt.to_period('M')
p=p.merge(ac,on='mese',validate='m:1')
p['comuni_A']=[len({a,b}&{x,y}) for a,b,x,y in p[['a','b','AP1','AP2']].values]
p['comune']=p[['date','piano']].max(axis=1)
p.to_csv(R/'traccia105.csv',index=False)
print(p.groupby('kind').comuni_A.value_counts());print(p[p['date']<p.piano]);print(p[(p['date']!=p.piano)&(p.kind=='M')][['piano','date']]);print(pd.DataFrame(qa))
