"""ET184. Singoli conti locali, senza aggregazione fra aree. Eseguire dalla radice della replica ET182."""
from pathlib import Path
import sys,os,hashlib,itertools,json,dataclasses
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'et182'))
from layers import *
from cross import combine
import layers
D=root/'et184';O=D/'out';W4=root/'tmp184';O.mkdir(exist_ok=True);W4.mkdir(exist_ok=True)
def spec():
 a=json.loads((OUT/'ricette.json').read_text())
 b=json.loads((root/'et183/out/regole.json').read_text())
 original={k:Recipe(**v) for k,v in a.items()}
 core={k:original[k] for k in STRAT}
 for k,v in b.items():
  if k in core:assert core[k]==Recipe(**v)
  core[k]=Recipe(**v)
 assert len(core)==24
 regs=core.copy()
 keys={v:k for k,v in regs.items()}
 assert len(keys)==24
 def add(name,v):
  if v not in keys:
   assert name not in regs
   keys[v]=name;regs[name]=v
  return keys[v]
 fac=[]
 for rule in ['E0000','E0244','E0344','E0444','E0414']:
  for cl,f7,c,cap,sh in itertools.product((0,1),repeat=5):
   typ={(0,0):'BOTH',(0,1):'NO_CLUSTER',(1,0):'NO_F7',(1,1):'D'}[(cl,f7)]
   rec=Recipe(rule,typ=typ,pol='C' if c else 'REF',cap=bool(cap),shock=bool(sh))
   nm=add(rule+'_'+f'{cl}{f7}{c}{cap}{sh}',rec)
   fac.append([nm,rule,cl,f7,c,cap,sh])
 assert len(set(r[0] for r in fac))==160
 aliases={}
 for k in ['base','MAIN']+[r.code.split(':')[0] for r in pd.read_csv(OUT/'layer.csv').itertuples()]+[s for s in original if s.startswith('M_')]:
  aliases[k]=add(k,original[k])
 for k,v in original.items():
  if v in keys:aliases[k]=keys[v]
 assert aliases['MAIN']=='B10'
 tests=[]
 for r in pd.read_csv(OUT/'layer.csv').itertuples():
  name,_,sc=r.code.partition(':')
  tests.append([r.id,r.layer,r.code,r.prova,aliases['base'],aliases[name],sc or 'base'])
 for n,k in [('08','cluster'),('09','no_F7'),('06','C'),('11','cap'),('12','no_More'),('13','no_Brake'),('13','OLD_TRAIL'),('13','no_TRAIL'),('14','wait4'),('11','no_reserve'),('11','no_shock'),('12','E0414'),('12','E0013'),('05','down')]:
  s='M_'+k; assert sum(v!=asdict(original[s])[z] for z,v in asdict(original['MAIN']).items())==1
  tests.append(['L'+n,'MAIN',s,k,'B10',aliases[s],'base'])
 return dict(main=list(core),models={k:asdict(v) for k,v in regs.items()},aliases=aliases,scenarios=SC,markets=M,metrics=MET,tests=tests,factorial=fac)
def prep():
 setup();combine()
 for n,rs in [('train',TRAIN),('valid',VALID)]:
  pred=pool(train,[('D',r) for r in rs],7)
  np.savez(W/f'grid_{n}.npz',R=rs,P=np.stack(pred))
def one(r):
 vals=np.empty((3,len(recs),4,len(MET)+58))
 preds=[]
 for mi,m in enumerate(M):
  zz=market(m); ts={typ:path(m,r,typ) for typ in types}
  for typ in need:
   if typ=='D' and r==0:y=runpred
   else:y=predcache(typ,r)
   if mi==0:preds.append(y)
  for j,(k,rec) in enumerate(recs.items()):
   t=ts[rec.typ];p=preds[need.index(rec.typ)] if rec.pol!='REF' else None
   ids,weight=apply(t,p,rec,output=True)
   q=zz.q;q['risk_mode'][:]=t.mode
   g=q['g7'] if rec.rule=='F7' else q['g'] if rec.cap else zz.nocap
   for si,sc in enumerate(SC):
    x=zz.book.run(ids,weight,q['dist'] if rec.brake else zz.fixed,g,sc,rec.reentry,rec.shock)
    vals[mi,j,si,:len(MET)]=metr(t,x)
    vals[mi,j,si,len(MET):]=np.diff(np.log(x['nav'][zz.months]))
    if r in [1,71,0]:
     assert np.array_equal(x['nav'],apply(t,p,rec,sc)['nav'])
 return vals,np.array(preds)
def main(trainonly):
 global recs,types,need,runpred
 if trainonly:assert not (O/'sigillo.txt').exists()
 else:assert hashlib.sha256((O/'scelte.json').read_bytes()).hexdigest()==(O/'sigillo.txt').read_text().strip()
 setup();s=spec()
 recs={k:Recipe(**v) for k,v in s['models'].items()}
 need=sorted({v.typ for v in recs.values() if v.pol!='REF'})
 types=sorted({v.typ for v in recs.values()})
 s['pred']=need
 s['dates']={m:market(m).days[market(m).months].strftime('%Y-%m-%d').tolist() for m in M}
 s['years']={m:market(m).y for m in M}
 if trainonly:
  (O/'schema.json').write_text(json.dumps(s,ensure_ascii=False,indent=1)+'\n')
  pd.DataFrame(s['factorial'],columns='id mappa cluster F7 C tetto shock'.split()).to_csv(O/'fattori.csv',index=False)
 else:assert s==json.loads((O/'schema.json').read_text())
 print('ricette',len(recs),'pred',need,flush=True)
 for m in M:
  for t in types:choices(m,t)
 stage='train' if trainonly else 'valid'
 loadpred(stage)
 rs=TRAIN if trainonly else VALID+[0]
 if not trainonly:runpred=train(('D',0))
 a=np.lib.format.open_memmap(W4/(stage+'.npy'),mode='w+',dtype=float,shape=(len(rs),3,len(recs),4,len(MET)+58))
 with mp.get_context('fork').Pool(7) as ex:
  ys=[]
  for i,(v,y) in enumerate(ex.imap(one,rs)):
   assert np.isfinite(v).all()
   a[i]=v;ys.append(y)
   if (i+1)%25==0:print(stage,i+1,flush=True)
 a.flush()
 np.savez_compressed(W4/('segnali_'+stage+'.npz'),r=rs,y=ys)
 print('OK',stage,a.shape,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prep':prep()
 else:main(sys.argv[1]=='train')
