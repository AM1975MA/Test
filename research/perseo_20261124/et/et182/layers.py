from grid import *
from dataclasses import dataclass,asdict,replace
@dataclass(frozen=True)
class Recipe:
 rule:str
 typ:str='D'
 pol:str='REF'
 trail:int=2
 brake:bool=True
 reserve:bool=True
 cap:bool=True
 shock:bool=True
 reentry:bool=True
 down:bool=False
def parse(s):
 r=s.split('+')[0]
 return Recipe(r,pol='C' if '+' in s else 'REF',trail=1 if r in ['U0000','F7'] else 2,brake=r.startswith('E'),reserve=r!='F7')
def apply(t,pred,rec,sc='base',details=False,output=False):
 assert t.typ==rec.typ
 flip=signal(t,pred,rec.pol) if rec.pol!='REF' else None
 scale=t.z.unit.copy()
 if rec.down:scale[(t.raw[:,12]<0)&(t.raw[:,13]<0)&t.z.test]=.5
 return run(t,rec.rule,sc,flip=flip,scale=scale,trail=rec.trail,brake=rec.brake,reserve=rec.reserve,cap=rec.cap,shock=rec.shock,reentry=rec.reentry,details=details,output=output)
def listtests(rec):
 return {'base':{},**{s:dict(typ=s) for s in BRANCH[1:]},
         'P':dict(pol='P'),'V':dict(pol='V'),'C':dict(pol='C'),'REF':dict(pol='REF'),'STRONG':dict(pol='STRONG'),
         'DOWN':dict(down=True),'NO_RESERVE':dict(reserve=False),'NO_SHOCK':dict(shock=False),'NO_CAP':dict(cap=False),
         'PARI':dict(rule='EPARI'),'DUE':dict(rule='EDUE'),'SOLO':dict(rule='ESOLO'),'NO_MORE':dict(rule='E0000'),
         'NO_TRAIL':dict(trail=0),'OLD_TRAIL':dict(trail=1),'NO_BRAKE':dict(brake=False),'WAIT4':dict(reentry=False)}
def predcache(typ,r):
 if typ=='D':return PRED[r]
 file=W/f'pred_{typ}_{r}.npy'
 if file.exists():return np.load(file)
 x=train((typ,r));np.save(file,x);return x
def calc(task):
 r,recs,allsc=task
 out=[]
 for typ in sorted(set(rec.typ for rec in recs.values())):
  need=any(rec.pol!='REF' and rec.typ==typ for rec in recs.values())
  y=predcache(typ,r) if need else None
  for m in M:
   t=path(m,r,typ)
   for label,rec in recs.items():
    if rec.typ!=typ:continue
    for sc in SC if allsc else SC[:1]:
     x=apply(t,y,rec,sc)
     out.append([m,r,label,sc,*metr(t,x),*np.diff(np.log(x['nav'][t.z.months]))])
 return out
MONTH=[str(x) for x in pd.period_range('2022-01','2026-10',freq='M')]
def evaluate(R,recs,allsc=False):
 setup()
 for rec in recs.values():
  for m in M:choices(m,rec.typ)
 rows=pool(calc,[(i,recs,allsc) for i in R],8)
 return pd.DataFrame([x for grp in rows for x in grp],columns=['market','r','name','scenario',*MET,*MONTH])
def sortres(df):
 sub=df[df.scenario=='base']
 agg=sub.groupby('name').agg(med=('cagr','median'),p10=('cagr',lambda x:x.quantile(.10)),avg=('cagr','mean'),dd90=('dd',lambda x:x.quantile(.90)),n=('r','size')).reset_index()
 return agg.sort_values(['med','p10','name'],ascending=[False,False,True]).reset_index(drop=True)
def loadpred(*stages):
 global PRED
 PRED={}
 for stage in stages:
  obj=np.load(W/f'grid_{stage}.npz');PRED.update(dict(zip(obj['R'].tolist(),obj['P'])))
def select():
 assert not SEAL.exists()
 loadpred('train')
 df=pd.read_csv(OUT/'griglia_train.csv');g0=df.iloc[0].rule
 rec=parse(g0);tests=listtests(rec)
 recs={name:parse(rule) for name,rule in STRAT.items()}
 single={key:replace(rec,**v) for key,v in tests.items()}
 recs.update(single)
 scores=evaluate(TRAIN,recs)
 tab=sortres(scores);write(tab,'selezione_singoli.csv')
 print('mappa',g0,tab.to_string(index=False),flush=True)
 assert abs(tab.set_index('name').loc['base','med']-df.iloc[0].med)<1e-10
 # Un solo vincitore per gruppo che cambia lo stesso parametro.
 top=[];used=set()
 for row in tab.itertuples():
  if row.name=='base':break
  if row.name not in tests or row.med<=float(df.iloc[0].med)+1e-10:continue
  change=tests[row.name];field=next(iter(change))
  if field not in used:used.add(field);top.append(row.name)
 cumulative={};a=rec
 for j,key in enumerate(top):
  a=replace(a,**tests[key]);cumulative['STEP'+str(j+1).zfill(2)]=a
 if cumulative:
  scores=pd.concat([scores,evaluate(TRAIN,cumulative)],ignore_index=True);recs.update(cumulative)
 tab=sortres(scores);write(tab,'scelta_630.csv');best=tab.iloc[0]['name']
 # Le parità tra regole identiche vanno alla forma originaria del confronto.
 if recs[best]==rec:best='base'
 lock=dict(grid=g0,positive=top,selected=best,spec=asdict(recs[best]),recipes={n:asdict(s) for n,s in recs.items()},
   gridsha=hashlib.sha256((OUT/'griglia_train.csv').read_bytes()).hexdigest())
 write(scores.iloc[:,:4+len(MET)],'risultati_630.csv.gz')
 SEAL.write_text(json.dumps(lock,indent=2,sort_keys=True)+'\n')
 print('LOCK',g0,top,best,recs[best],flush=True)
 print(tab.head().to_string(index=False))
if __name__=='__main__':select()
