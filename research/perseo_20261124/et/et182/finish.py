"""Lettura fuori dalla selezione, ripetizioni complete e portafogli misti."""
import layers as ly
from layers import *
from cross import XSEAL,interpret,joined,codes
from itertools import chain
def readlock():
 j=json.loads(SEAL.read_text());e=json.loads(XSEAL.read_text())
 return j,{k:Recipe(**v) for k,v in j['recipes'].items()},Recipe(**e['spec'])
def summary(d,ref='UNICA',extra=[]):
 key=['market','r','scenario']
 base=d[d.name==ref].set_index(key)[['cagr','dd','orders']].rename(columns=lambda c:c+'0')
 x=d.join(base,on=key)
 assert x.cagr0.notna().all()
 cols=['scenario','name']+extra;out=[]
 for k,g in x.groupby(cols,sort=False):
  a=g.cagr.values;delta=a-g.cagr0.values;dd=g.dd.values
  p10,p25,p50,p75,p90=np.percentile(a,[10,25,50,75,90])
  hist,cnt=np.unique(np.floor(a*20).astype(int),return_counts=True)
  modes=hist[cnt==cnt.max()]
  out.append([*k,len(a),p50,p10,p25,p75,p90,a.mean(),p75-p25,','.join(str(s*5) for s in modes),cnt.max(),np.median(dd),np.quantile(dd,.9),np.median(delta),p50-np.median(g.cagr0),np.mean(delta>1e-10),np.mean(abs(delta)<=1e-10),np.mean(delta< -1e-10),np.mean(a<0),np.median(g.turnover),np.median(g.orders),np.median(g.fees),np.median(dd-g.dd0),np.mean((dd-g.dd0)<=.01000000001)])
 return pd.DataFrame(out,columns=cols+'n med p10 p25 p75 p90 mean iqr mode_lower_pp mode_count medianDD dd90 medDelta diffMedians win tie loss negative turnover orders fees ddDelta ddLimit'.split())
def walkfit():
 data=np.load(W/'grid_train.npz')['X'];seq=[];track=[]
 for j in range(3):
  score=data[:,:,:,2+j].reshape(-1,len(GRID))
  ix=sorted(range(len(GRID)),key=lambda i:(-np.median(score[:,i]),-np.quantile(score[:,i],.10),GRID[i]))[0]
  seq.append(GRID[ix])
  track.append([2024+j,f'{2023+j}-11',630,GRID[ix]])
 write(pd.DataFrame(track,columns=['year','until_open','n','choice']),'annuale.csv');return seq
def walkone(r):
 x=ly.PRED[r];items=[]
 for m in M:
  t=path(m,r);z=t.z;info=t.info.copy();ff=signal(t,x,'C')
  yr=z.days[z.ix].year.to_numpy();mix=z.empty.copy()
  for j,id in enumerate(SEQ):
   keep=(yr==2024+j)
   w=info[keep,1]
   info[keep,1]=np.where(w>.5,w+(1-w)*digit(id[1:5])[info[keep,2].astype(int)]/4,w)
   if '+' in id:mix[keep]=ff[keep]
  t.info=info
  obj=run(t,flip=mix);v=obj['nav'][z.months[24:]]
  items.append([m,r,'WF','base',*metr(t,obj),*np.diff(np.log(obj['nav'][z.months]))])
 return items
def tag(d):
 d=d.copy();d['pct']=np.where(d.r==0,100,40+20*((d.r-1)//100));d['rep']=1+(d.r-1)%100
 d['split']=np.where(d.r.eq(0),'full',np.where(d.rep<=70,'train','valid'));return d
def calcmain():
 global SEQ
 setup();loadpred('train','valid')
 ly.PRED[0]=train(('D',0))
 R=list(range(301))
 j,rec,e=readlock()
 a,b=joined('train'),joined('valid')
 combined=np.concatenate([a,b])
 tab=statsgrid(combined.reshape(-1,10000,2),codes())
 write(tab,'incroci_900.csv.gz')
 same=statsgrid(np.concatenate([np.load(W/f'grid_{stage}.npz')['X'][:,:,:,:2] for stage in ['train','valid']]).reshape(-1,1250,2),GRID)
 write(same,'griglia_900.csv')
 best=tab.iloc[0].rule
 rec['MAIN']=Recipe(**j['spec']);rec['EXTRA']=e;rec['MAX900']=interpret(best)
 print('Massimo 900',best,flush=True)
 reg=[]
 for grp,Y in [('train',a),('valid',b),('all',combined)]:
  for i,m in enumerate(M):
   g=statsgrid(Y[:,i],codes())
   reg.extend([[grp,m,l.rule,l.med,l.p10,l.dd90] for l in g.head(5).itertuples()])
 write(pd.DataFrame(reg,columns='split market rule med p10 dd90'.split()),'massimi_locali.csv')
 # Attribuzione sul risultato composto, inclusi i 4 confronti in cui la selezione cambia.
 r=rec['MAIN']
 rec.update({'M_cluster':replace(r,typ='D'),'M_cap':replace(r,cap=True),'M_no_F7':replace(r,typ='BOTH'),'M_C':replace(r,pol='C'),
    'M_no_More':replace(r,rule='E0000'),'M_no_Brake':replace(r,brake=False),'M_OLD_TRAIL':replace(r,trail=1),'M_no_TRAIL':replace(r,trail=0),
    'M_wait4':replace(r,reentry=False),'M_no_reserve':replace(r,reserve=False),'M_no_shock':replace(r,shock=False),
    'M_E0414':replace(r,rule='E0414'),'M_E0013':replace(r,rule='E0013'),'M_down':replace(r,down=True)})
 (OUT/'ricette.json').write_text(json.dumps({k:asdict(v) for k,v in rec.items()},indent=1)+'\n')
 unique={v:k for k,v in rec.items()}
 sub=evaluate(R,{k:v for v,k in unique.items()},True)
 d=pd.concat([sub[sub.name==unique[v]].assign(name=k) for k,v in rec.items()],ignore_index=True)
 SEQ=walkfit();wf=pd.DataFrame(list(chain.from_iterable(pool(walkone,R))),columns=['market','r','name','scenario',*MET,*MONTH])
 d=tag(pd.concat([d,wf],ignore_index=True))
 # Confronti duplicati sulle scelte e i dati indipendenti dalla selezione.
 g=d[(d.r>0)&(d.scenario=='base')]
 for n in ('MAIN','EXTRA','MAX900','E0414','E0414+C'):
  r=rec[n]
  col=codes().index(f'{r.typ}|{int(r.cap)}|{r.rule}'+('+C' if r.pol=='C' else ''))
  idx=pd.MultiIndex.from_product([TRAIN+VALID,M],names=['r','market'])
  np.testing.assert_allclose(g[g.name==n].set_index(['r','market']).reindex(idx)[['cagr','dd']].values,combined[:,:,col,:].reshape(-1,2),atol=1.e-12,rtol=0.)
 assert np.isfinite(d[MONTH].to_numpy()).all()
 assert np.max(np.abs(d[MONTH].sum(axis=1)-np.log(d.nav1/d.nav0)))<1.e-9
 write(d.drop(columns=MONTH),'conti.csv.gz')
 write(d[(d.scenario=='base')|d.name.isin(['UNICA','MAIN','EXTRA','MAX900'])][['market','r','name','scenario']+MONTH],'mesi.csv.gz')
 write(d[(d.r==0)&(d.name.isin([*STRAT,'MAIN','EXTRA','MAX900','base','WF']))].drop(columns=MONTH),'controlli100.csv')
 compose(d)
def compose(d):
 test=d[d.r>0];b=test[test.scenario=='base']
 agg=summary(test)
 write(agg,'sintesi.csv');write(summary(b,extra=['split']),'selezione_verifica.csv')
 write(summary(b,extra=['market']),'per_mercato.csv');write(summary(b,extra=['pct']),'per_taglia.csv')
 write(summary(b,extra=['market','pct']),'nove_gruppi.csv')
 write(summary(test[test.name.isin([*STRAT,'base','MAIN','EXTRA','MAX900'])],extra=['market','split']),'scenari_area_fase.csv')
 write(summary(b,'base'),'variazioni_E0444.csv');write(summary(b,'MAIN'),'variazioni_ricomposta.csv')
 years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2024-01-02')).days/365.2425
 g=b[b.name.isin([*STRAT,'base','MAIN','EXTRA','MAX900','WF'])].copy()
 g['cagr']=np.expm1(g[MONTH[24:]].sum(axis=1)/years)
 write(summary(g,extra=['split'])[['name','split','med','p10','win','tie','medDelta']],'periodo_2024_26.csv')
 print(agg[(agg.scenario=='base')&agg.name.isin([*STRAT,'MAIN','EXTRA','MAX900','base'])][['name','med','p10','dd90','medDelta','win']].to_string(index=False),flush=True)
if __name__=='__main__':calcmain()
