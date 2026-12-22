import numpy as np,pandas as pd
from scipy.stats import rankdata
D=np.load('Perseo_J1_input.npz');L=np.load('J1_lock.npz')
np.seterr(divide='ignore',invalid='ignore')
rng=np.random.default_rng(231204)
blocks={}
for b in (3,6):
 ii=(rng.integers(34,size=(20000,(33+b)//b,1))+np.arange(b)).reshape(20000,-1)[:,:34]%34
 W=np.zeros((20000,34))
 np.add.at(W,(np.arange(20000)[:,None],ii),1)
 blocks[b]=W
cats=[];pans=[];bands=[];months=[];cal=[];top=[];bounds=[];year=[];records=[]
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
def measures(X):
 a,b,c,d,e,h,g,i,j,r,s,n=X.T
 return dict(BA_J=50*(c/a+d/b),BA_R=50*(e/a+h/b),TPR_J=100*c/a,TNR_J=100*d/b,TPR_R=100*e/a,TNR_R=100*h/b,
  Brier_J=g/n,Brier_f=i/n,Brier_B=j/n,Brier_noR=r/n,share=a/n,q=s/n,
  gain_Brier=(i-g)/n,gain_BA=50*((c-e)/a+(d-h)/b),gain_R=(r-g)/n)
for m in ('TR','USA','EU'):
 t,f,B,R,y,fa,old,bits,groups,orig,dates=[D[m+k] for k in 't f B R y fam old bits groups orig dates'.split()]
 q,no,pu,p0,pdwn=L[m].T
 ok=np.isfinite(y);ex=ok&(abs(y)>=.03);pos=y>=.03;neg=y<=-.03;hit=q>f;r=R>=0
 def mask(g):return (bits>>list(groups).index(g))&1>0
 yr=np.array([int(x[:4]) for x in dates])
 def conf(ix,ext):
  ix=ix[ext[ix]]
  key=t[ix]*(fa.max()+1)+fa[ix];w=1/np.bincount(key)[key]
  w/=np.bincount(t[ix],w)[t[ix]]
  return ix,w
 def summarize(ix):
  l,w=conf(ix,ex)
  P=pos[l];U=hit[l];V=r[l]
  vals=[P,~P,P&U,~P&~U,P&V,~P&~V,*[(P-a[l])**2 for a in [q,f,old,no]],q[l],np.ones(len(l))]
  mat=np.column_stack([np.bincount(t[l],w*z,minlength=34) for z in vals])
  return mat
 for g in ('cat','common','O_dec','O_10','F7','A2_dec'):
  M=mask(g)
  for b,id in enumerate(ids):
   ix=np.flatnonzero(M[b]); mat=summarize(ix)
   res=measures(mat.sum(0));u=ix[ex[ix]]
   row=dict(area=m,group=g,basket=id,slots=len(ix),obs=ok[ix].sum(),ext=len(u),up=pos[u].sum(),down=neg[u].sum(),dates=len(np.unique(t[u])),**res)
   if id:
    pans.append(row);continue
   l,w=conf(ix,ok);w/=sum(w)
   def score3(z):return w@((B[l]*z[l]-pos[l])**2+(p0[l]-~ex[l])**2+(B[l]*(1-z[l])-neg[l])**2)
   row.update(Brier3_J=score3(q),Brier3_f=score3(f),Brier3_B=score3(old),p_up=w@pu[l],p_dn=w@pdwn[l],o_up=w@pos[l],o_dn=w@neg[l],
    TP=(hit[u]&pos[u]).sum(),TN=(~hit[u]&neg[u]).sum(),RTP=(r[u]&pos[u]).sum(),RTN=(~r[u]&neg[u]).sum())
   A=[]
   for month in range(34):
    z=u[t[u]==month];p=pos[z].sum();n=len(z)-p
    if n*p:A.append([(rankdata(x[z])[pos[z]].sum()-p*(p+1)/2)/(n*p) for x in (q,R,no)])
    months.append(dict(area=m,group=g,date=dates[month],ext=len(z),**measures(mat[month])))
   row.update(auc_dates=len(A),auc_J=np.mean(A,0)[0] if A else np.nan,auc_R=np.mean(A,0)[1] if A else np.nan,auc_noR=np.mean(A,0)[2] if A else np.nan)
   cats.append(row)
   for yy in np.unique(yr):
    year.append(dict(area=m,group=g,year=yy,**measures(mat[yr==yy].sum(0))))
   for k,v in blocks.items():
    allb=measures(v@mat)
    for met in ['gain_Brier','gain_BA','gain_R','BA_J']:
     z=allb[met];lo,hi=np.nanquantile(z,[.00625,.99375])
     omit=[measures(mat[yr!=yy].sum(0))[met] for yy in np.unique(yr)]
     bands.append(dict(area=m,group=g,metric=met,block=k,estimate=res[met],lo=lo,hi=hi,valid=np.isfinite(z).sum(),min_omit=min(omit),max_omit=max(omit)))
   # Bounds for the equally weighted gain per extreme, optimizing unknown labels and number of extremes.
   mis=ix[~ok[ix]];base=((f[u]-pos[u])**2-(q[u]-pos[u])**2).sum()
   h=np.array([(f[mis]-s)**2-(q[mis]-s)**2 for s in (0,1)])
   den=len(u)+np.arange(len(mis)+1)
   low=(base+np.r_[0,np.cumsum(np.sort(h.min(0)))])/den
   high=(base+np.r_[0,np.cumsum(np.sort(h.max(0))[::-1])])/den
   bounds.append(dict(area=m,group=g,missing=len(mis),gain_raw=base/len(u),min_gain=low.min(),max_gain=high.max()))
   for name,z,truth,cond in [('q',q,pos,ex),('up',pu,pos,ok),('down',pdwn,neg,ok)]:
    vv,ww=conf(ix,cond)
    for start in range(5):
     sl=np.minimum((5*z[vv]).astype(int),4)==start
     if sl.any():cal.append(dict(area=m,group=g,target=name,lower=start/5,n=sl.sum(),pred=np.average(z[vv][sl],weights=ww[sl]),obs=np.average(truth[vv][sl],weights=ww[sl])))
 A=mask('common');O=mask('O_10');s=pu-pdwn
 for b,id in enumerate(ids):
  data=[]
  for k in range(34):
   ix=np.flatnonzero(A[b]&(t==k));ix=ix[np.argsort(orig[ix],kind='stable')[:20]]
   ref=ix[:10];assert O[b,ref].all()
   test=ix[np.argsort(-s[ix],kind='stable')[:10]]
   valid=ok[np.r_[ref,test]].all()
   def measure(z):
    return [100*(pos[z].mean()-neg[z].mean()),100*y[z].mean(),100*neg[z].mean()]
   if valid:data.append(np.r_[measure(ref),measure(test)])
   if id==0:records.append(dict(area=m,date=dates[k],complete=valid,replaced=len(set(test)-set(ref)),**dict(zip('O_net O_ret O_down J_net J_ret J_down'.split(),data[-1] if valid else [np.nan]*6))))
  a=np.mean(data,0) if data else np.full(6,np.nan)
  top.append(dict(area=m,basket=id,n=len(data),delta_net=a[3]-a[0],delta_ret=a[4]-a[1],delta_down=a[5]-a[2],**dict(zip('O_net O_ret O_down J_net J_ret J_down'.split(),a))))
for name,rows in zip('catalogo panieri bande mesi calibrazione top10 mancanti anni rinnovi'.split(),[cats,pans,bands,months,cal,top,bounds,year,records]):
 pd.DataFrame(rows).to_csv('J1_'+name+'.csv',index=False,float_format='%.10g')
C=pd.DataFrame(cats)
print(C[['area','group','obs','ext','BA_J','BA_R','Brier_J','Brier_f','gain_Brier','gain_R','auc_J','auc_R']].round(5).to_string(index=False))
print(pd.DataFrame(bands).query("area=='TR' and group in ['O_dec','F7']").round(6).to_string(index=False))
print(pd.DataFrame(top).query('basket==0').round(4).to_string(index=False))
