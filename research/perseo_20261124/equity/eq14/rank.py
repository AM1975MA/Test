import sys
sys.path.insert(0,'eq12')
from scelta import *
import scelta
R=Path('eq14')
auto='auto' in sys.argv
if auto:
 pa,ra,audit=parentsA()
 pd.testing.assert_frame_equal(pd.read_csv(O/'A/fonti.csv'),audit.assign(piano=audit.piano.astype(str),noto=audit.noto.astype(str),segnale=audit.segnale.astype(str)))
pc,rc=parentsC()
us=arrays('USA')
past=pd.DataFrame(us['close'],columns=us['names'],index=pd.DatetimeIndex(us['dates']))
for m in M:
 raw=arrays(m);names=pd.Index(raw['names']);n=len(names)
 c=pd.DataFrame(raw['close'],columns=names,index=pd.DatetimeIndex(raw['dates']))
 dates=pd.DatetimeIndex(np.load(T/f'prices_{m}.npz')['dates'])
 vu=np.load(T/f'{m}_CM.npz');common=dates[vu['ix']]
 if auto:
  pair=np.stack([names.get_indexer(t) for t in pa[m][['a','b']].values])
  assert (pa[m].index<=common).all()
  loc=np.stack([ra[m][str(d)[:7]][:2] for d in common])
  np.savez(T/f'auto{m}.npz',AL=loc,AP=pair,H149=np.load(T/f'ampio{m}.npy'))
  continue
 f=pd.concat([pd.read_csv(x) for x in (P/'u76/results'/m).glob('CANDIDATI_*.csv.gz')])
 if m=='EU':
  a=pd.read_csv(F.parent/'results/calendar_eu.csv.gz');f=pd.concat([a,f[~f.date.isin(a.date)]])
 f=f[f.eligible&f.ticker.isin(names)&f['rank'].notna()]
 regional=pd.read_csv('orig/Perseo_F29/frozen/project/u91/risultati/selezione_regionale.csv',parse_dates=['date','known']).query("market==@m and date<'2026-11-02'")
 assert (regional.known<regional.date).all() and (regional.date<=common).all()
 v={}
 for k in ['108','109']:
  p=pd.read_csv(T/f'{m}_{k}.csv',parse_dates=['date','known']).query("date<'2026-11-02'")
  pp=p[~p.date.dt.to_period('M').duplicated()]
  assert len(pp)==82 and (pp.date<=common).all()
  v['U'+k]=np.stack([names.get_indexer(t) for t in pp[['a','b']].values])
 v['REG']=np.stack([names.get_indexer(t) for t in regional[['a','b']].values]);v['REG'][v['REG']<0]=n
 loc=[];proxy=[];info=[]
 for d in common:
  mo=str(d)[:7];g=f[f.date.str[:7]==mo];stamp=pd.Timestamp(g.date.min())
  assert g.date.nunique()==1 and stamp<=d
  ids=rc[m][mo];ls=names[ids[:2]].tolist();loc.append(ids[:2])
  lead=[None,None]
  # Sulle serie regionali il benchmark europeo di EQ12 è EXSA.DE.
  if m!='USA':
   h=c.loc[c.index<stamp].tail(400);a=past.loc[past.index<stamp].tail(400)
   # Le date di ranking USA devono essere disponibili alla formazione locale.
   usa=rusa[mo]
   if usa[0]<stamp:
    lead,_=tracking(h,a,m,stamp,usa[1],names.isin(names[ids]))
  else:
   if not loc[:-1]:rusa={}
   rusa[mo]=(pd.Timestamp(g[['known','score_date']].max().max()),ls)
  pair=lead.copy()
  for i,t in enumerate(pair):
   if t is None or t==pair[1-i]:
    pair[i]=ls[i] if ls[i]!=pair[1-i] else next(x for x in names[ids] if x!=pair[1-i])
  assert pair[0]!=pair[1]
  proxy.append(names.get_indexer(pair))
  info.append([d,stamp,*ls,*lead,*pair])
 if m!='USA':assert (np.array(loc)!=np.array(proxy)).any()
 v.update(HL=np.array(loc),HP=np.array(proxy))
 np.savez(T/f'storico{m}.npz',**v)
 pd.DataFrame(info,columns='data formazione loc1 loc2 proxy1 proxy2 scelta1 scelta2'.split()).to_csv(T/f'equivalenti{m}.csv',index=False)
 print(m,flush=True)
