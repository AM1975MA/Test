"""Esclusioni di famiglia e verifica delle previsioni, con gli stessi parametri di conto."""
from finish import *
def family(job):
 m,r=job;t=path(m,r)
 # Sensibilità di eliminazione locale. Le ultime proposte F7 del riferimento
 # sono filtrate per i nomi residui. C si riaddestra con gli altri due cataloghi integri.
 data=from_pairs(np.concatenate([learn(t) if a==m else OLD[a] for a in M]))
 fam=pd.read_csv(W/f'families_{m}.csv');name=fam.ident[fam.family==r-301].iat[0]
 return [[m,r-301,name,s,*metr(t,apply(t,data,parse(rule)))] for s,rule in STRAT.items()]
def family_run():
 global OLD
 setup();OLD={m:learn(path(m,0)) for m in M}
 jobs=[(m,r) for m in M for r in range(301,len(choices(m,'D')[0]))]
 d=pd.DataFrame(list(chain.from_iterable(pool(family,jobs,5))),columns=['market','family','identifier','name',*MET])
 ref=pd.read_csv(OUT/'parita_conti.csv').query("scenario=='base'").set_index(['market','strategy']).cagr
 d['difference']=d.cagr-ref.reindex(pd.MultiIndex.from_frame(d[['market','name']])).values
 write(d,'famiglie.csv.gz')
 f=d.loc[d.groupby(['market','name']).difference.idxmin()]
 write(f,'famiglia_critica.csv')
 print('famiglie',len(jobs),flush=True)
def forecast():
 setup();loadpred('train','valid')
 rows=[];impact=[]
 for m in M:
  z=market(m);l=np.flatnonzero(z.test);ticks=z.q['tickers']
  for r in range(1,301):
   t=path(m,r)
   pred=ly.PRED[r];p=pred[pred[:,11]==M.index(m)];act=signal(t,pred,'C')
   mask=np.load(W/f'mask_{m}.npy',mmap_mode='r')[r-1]
   assert mask[t.ids[l]].all()
   rows.extend([[m,r,str(z.days[z.ix[j]].date()),str(z.days[z.cut[j]].date()),str(z.days[z.end[j]].date()),ticks[t.ids[j,0]],ticks[t.ids[j,1]],*t.info[j],int(t.raw[j,5]),int(t.raw[j,6]),*p[i,:9],*p[i,12:],int(act[j])] for i,j in enumerate(l)])
   for typ in ['D','NO_CLUSTER','BOTH','ORIG']:
    y=path(m,r,typ);a=y.raw[l]
    assert mask[y.ids[l]].all()
    allp=path(m,0)
    v=(np.sort(y.ids[l],axis=1)!=np.sort(allp.ids[l],axis=1)).any(1)
    impact.append([m,r,typ,len(l),a[:,5].sum(),a[:,6].sum(),v.sum(),a[:,4].sum(),(y.info[l,1]>.7).sum(),((y.info[l,2]>0)&(y.info[l,1]>.5)).sum(),(y.info[l,1]==.5).sum(),(~z.q['observed'][z.ix[l,None],y.ids[l]]).sum()])
 cols='market r date cutoff end fav other w7 orig state reserve original_pair swap z21 z63 day_night breadth vol_ratio confirmed win gain spread p v C'.split()
 p=tag(pd.DataFrame(rows,columns=cols));h=tag(pd.DataFrame(impact,columns='market r typ n retained swap changed reserve reinforced concentrated neutral missing_open'.split()))
 assert len(p)==58200 and (p.cutoff<p.date).all()
 write(p,'segnali.csv.gz');write(h,'piani_per_paniere.csv.gz')
 write(h.groupby(['market','typ'])['n retained swap changed reserve reinforced concentrated neutral missing_open'.split()].sum().reset_index(),'piani.csv')
 a=p[p.date>='2024'].copy()
 ok=a.win.notna()&a.p.notna()
 b=a[ok].copy();b['correctC']=np.where(b.C==1,b.win,1-b.win)
 b['correctP']=np.where(b.p>.5,b.win,1-b.win)
 b['correctV']=np.where(b.v>0,b.win,1-b.win)
 b['hitNet']=np.where(b.v>0,b.gain>1e-12,b.gain< -1e-12).astype(float);b.loc[b.gain.abs()<=1e-12,'hitNet']=.5
 b['correctFav']=1-b.win
 b['brier']=(b.win-b.p)**2;b['MSE_V']=(b.gain-b.v)**2;b['MSE_0']=b.gain**2
 summary=[]
 for m in M:
  for split in ['train','valid','all']:
   aa=a[(a.market==m)&((a.split==split)|(split=='all'))];bb=b[(b.market==m)&((b.split==split)|(split=='all'))]
   act=bb[bb.C==1]
   summary.append([m,split,len(aa),len(bb),aa.p.notna().sum(),aa.C.sum(),len(act),len(act.drop_duplicates(['date','fav','other'])),*bb[['correctFav','correctP','correctV','hitNet','correctC','brier','MSE_V','MSE_0']].mean(),act.gain.mean(),(act.gain>0).mean()])
 write(pd.DataFrame(summary,columns='market split n valid forecast C nC packet hitFav hitP hitVgross hitVnet hitC brier mseV mse0 meanGain shareGain'.split()),'previsione.csv')
 print('segnali',len(p),flush=True)
if __name__=='__main__':forecast();family_run()
