from calibra import *
Q=pd.read_csv('J1b_lock.csv',float_precision='round_trip')
L=np.load('J1_lock.npz')
rows=[];summary=[]
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
for m in ['TR','USA','EU']:
 t,f,B,y,fa,cuts,groups,bits,dates=data(m)
 def prob(g):return Q[(Q.area==m)&(Q.group==g)].Q.to_numpy()
 yr=np.array([int(dt[:4]) for dt in dates]);uc=monthly(t,y,fa,np.ones(len(y),bool))
 for g in ['F7','O_dec','O_10']:
  A=(bits>>list(groups).index(g))&1>0
  z=np.vstack([f,prob('cat')[t],L[m][:,0],prob(g)[t]])
  for id,a in zip(ids,A):
   u=monthly(t,y,fa,a)
   def score(ext):
    ix=np.flatnonzero(a&np.isfinite(y)&((abs(y)>=.03) if ext else True))
    key=t[ix]*(1+fa.max())+fa[ix]
    w=1/np.bincount(key)[key]
    w/=np.bincount(t[ix],w)[t[ix]]
    p=z[:,ix];b=B[ix];pos=y[ix]>=.03;neg=y[ix]<=-.03
    e=(p-pos)**2 if ext else (b*p-pos)**2+(b*(1-p)-neg)**2+(b-(pos|neg))**2
    loss=np.zeros((34,4));np.add.at(loss,t[ix],(w*e).T)
    loss[np.bincount(t[ix],minlength=34)==0]=np.nan
    return loss
   S=score(True);T=score(False)
   r=dict(area=m,group=g,basket=id,vs_f=np.nanmean(S[:,0]-S[:,3]),vs_C=np.nanmean(S[:,1]-S[:,3]),vs_J=np.nanmean(S[:,2]-S[:,3]),vs_f3=np.nanmean(T[:,0]-T[:,3]))
   rows.append(r)
   if id:continue
   base=Q[(Q.area==m)&(Q.group==g)].f.to_numpy();qs=prob(g)
   ef=np.where(np.isfinite(u),u*qs/base+(1-u)*(1-qs)/(1-base),1.)
   for period,mask in [('full',np.ones(34,bool)),('after12',np.arange(34)>=12)]+[('omit'+str(y0),yr!=y0) for y0 in np.unique(yr)]:
    s=np.nanmean(S[mask],0);tr=np.nanmean(T[mask],0)
    summary.append(dict(area=m,group=g,period=period,dates=np.isfinite(u[mask]).sum(),gap=np.nanmean((u-uc)[mask]),pS=np.nanmean(qs[mask&np.isfinite(u)]),observed=np.nanmean(u[mask]),B_f=s[0],B_C=s[1],B_J=s[2],B_S=s[3],gain=s[0]-s[3],vs_C=s[1]-s[3],vs_J=s[2]-s[3],B3_f=tr[0],B3_C=tr[1],B3_J=tr[2],B3_S=tr[3],gain3=tr[0]-tr[3],E=(ef[::2].prod()+ef[1::2].prod())/2 if period=='full' else np.nan))
Z=pd.DataFrame(summary)
Z.to_csv('J1b_risultati.csv',index=False)
W=pd.DataFrame(rows);W.to_csv('J1b_panieri.csv',index=False)
print(Z[Z.period=='full'].round(5).to_string(index=False))
print(Z[Z.group=='F7'][['area','period','gain','vs_C','vs_J','gain3']].round(6).to_string(index=False))
print(W.query('basket!=0').groupby(['area','group'])[['vs_f','vs_C','vs_J','vs_f3']].agg(['median',lambda x:(x>0).sum()]).round(6))
