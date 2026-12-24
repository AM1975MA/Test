from data import *
from itertools import combinations
pens=np.array([.01,.1,1.,10.])
def design(d):
 R=d[['m1','m5','m10','m20']].values
 G=np.eye(5)[d.day];V=d[['mvol']].values;P=d[['mb5','mb20']].values
 F=dict(G=G,V=V,P=P)
 X={'R'+''.join(c):np.column_stack([R]+[F[k] for k in c]) for i in range(4) for c in combinations('GVP',i)}
 X['C']=X['RGVP']
 X['I']=np.column_stack([X['C'],G*V,G*P[:,0:1],G*P[:,1:2],V*P])
 return X
def run(ar):
 data=pd.read_csv(root/(ar+'_data.csv.gz'),float_precision='round_trip')
 audit=[];outs=[]
 for ix in ['all','ex']:
  for freq in ['daily','weekly']:
   d=data[(data['index']==ix)&((freq=='daily')|(data.weekly==1))].copy().reset_index(drop=True)
   X=design(d)
   if freq=='weekly':X={'RVP':X['RVP']}
   months=d.date.str[:7].values; t=d.t.values;y=d.M2.values;up=(y>0).astype(float);ok=np.isfinite(y)&(y!=0)
   scores={k:np.full((len(y),4),np.nan) for k in X}
   for mo in np.unique(months[months>='2022']):
    test=months==mo;cut=t[test].min();tr=(t+2<cut)&ok
    val=tr&(months>='2022')
    assert tr.sum()>30 and (t[tr]+2).max()<cut and (mo<'2024' or val.sum()>30)
    z=d.loc[test,'area date t day weekly index n nf mvol mb5 mb20'.split()].copy()
    z['mode']=freq;z['med']=d.mvol[tr].median();z['Freq']=up[tr].mean();z['Flat']=.5
    z['Day']=z.day.map(pd.Series(up[tr],index=d.day[tr]).groupby(level=0).mean()) if freq=='daily' else np.nan
    for k,x in X.items():
     target=up if k=='C' else y
     u=x[tr].mean(0);sd=x[tr].std(0).clip(1e-8);Z=(x[tr]-u)/sd
     a=Z.T@Z/tr.sum();mu=target[tr].mean();b=Z.T@(target[tr]-mu)/tr.sum()
     coef=np.stack([np.linalg.solve(a+p*np.eye(len(a)),b) for p in pens],axis=1)
     s=scores[k];s[test]=mu+((x[test]-u)/sd)@coef
     if k=='C':s[test]=s[test].clip(0,1)
     loss=np.mean((s[val]-target[val,None])**2,axis=0) if val.any() else np.full(4,np.nan)
     j=None
     if mo>='2024':
      assert np.isfinite(loss).all()
      j=loss.argmin();f=s[test,j]
      z[k]=f if k=='C' else ((target[val]-s[val,j])[:,None]+f>0).mean(0)
     audit.append([ar,ix,freq,k,mo,cut,tr.sum(),(t[tr]+2).max(),val.sum(),(t[val]+2).max() if val.any() else None,pens[j] if j!=None else None,*loss])
    if mo>='2024':outs.append(z)
 o=pd.concat(outs);ref=pd.read_csv('p14/'+ar+'_market_locked.csv.gz')
 j=o[o['mode']=='weekly'].merge(ref[ref.h==2],on=['date','index'],validate='one_to_one')
 assert len(j)==296 and np.allclose(j.RVP,j.pM,rtol=0,atol=1e-12)
 assert o[o['mode']=='daily'].notna().all().all()
 write(o,ar+'_locked');pd.DataFrame(audit,columns='area index mode model month cut train train_end val val_end penalty loss01 loss1 loss_one loss_ten'.split()).to_csv(root/(ar+'_audit.csv'),index=False)
 print(ar,len(o),len(j))
if __name__=='__main__':run(sys.argv[1])
