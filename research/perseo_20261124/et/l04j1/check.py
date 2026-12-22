"""Alternate implementation with pandas, including descriptive post-hoc check for C."""
from calibra import *
L=np.load('J1_lock.npz');Q=pd.read_csv('J1b_lock.csv',float_precision='round_trip')
ref=pd.read_csv('s2/catalog.csv');cat=pd.read_csv("J1_catalogo.csv");out=[]
Z=pd.read_csv('J1b_risultati.csv');pans=pd.read_csv('J1b_panieri.csv').query('basket>0')
rng=np.random.default_rng(231204);draw={}
for b in (3,6):
 draw[b]=(rng.integers(34,size=(20000,(33+b)//b,1))+np.arange(b)).reshape(20000,-1)[:,:34]%34
for m in ['TR','USA','EU']:
 t,f,B,y,fa,cuts,groups,bits,dates=data(m)
 qs=Q.query('area==@m and group=="cat"').Q.values
 s=pd.DataFrame(dict(t=t,f=f,c=qs[t],fam=fa,y=y,z=(y>=.03)*1.,B=B,J=L[m][:,0],R=D[m+'R']))
 for g in cat.group.unique():
  v=s[(bits[-1]>>list(groups).index(g))&1>0].dropna()
  v=v[abs(v.y)>=.03].copy()
  v['w']=1/v.groupby(['t','fam']).z.transform('size')
  v.w/=v.groupby('t').w.transform('sum')
  def ba(up):return 50*(v.w[up&(v.z==1)].sum()/v.w[v.z==1].sum()+v.w[~up&(v.z==0)].sum()/v.w[v.z==0].sum())
  a=cat.query('area==@m and group==@g').iloc[0];o=ref.query('m==@m and group==@g').iloc[0]
  assert a.ext==o.ext==len(v) and a.obs==o.obs
  np.testing.assert_allclose([ba(v.J>v.f),ba(v.R>=0),ba(v.R>=0),np.average((v.J-v.z)**2,weights=v.w)],[a.BA_J,a.BA_R,o.BA,a.Brier_J],rtol=0,atol=1e-6)
  if g=='cat':
   u=(v.z*v.w).groupby(v.t).sum()
   for k in range(34):
    prev=u[cuts[u.index]+19<cuts[k]]
    assert abs(qs[k]-(12*f[t==k][0]+prev.sum())/(12+len(prev)))<1e-13
  if g not in ['F7','O_dec','O_10']:continue
  z=Z.query('area==@m and group==@g and period=="full"').iloc[0]
  delta=(((v.f-v.z)**2-(v.c-v.z)**2)*v.w).groupby(v.t).sum().reindex(range(34)).values
  assert abs(np.nanmean(delta)-(z.B_f-z.B_C))<1e-12
  pv=pans.query('area==@m and group==@g')
  gain=pv.vs_f-pv.vs_C
  ef=(v.z*v.c/v.f+(1-v.z)*(1-v.c)/(1-v.f))*v.w
  et=ef.groupby(v.t).sum().reindex(range(34),fill_value=1).values
  years=np.array([int(x[:4]) for x in dates])
  om=[np.nanmean(delta[years!=i]) for i in np.unique(years)]
  r=dict(area=m,group=g,gain=np.nanmean(delta),relative=100*np.nanmean(delta)/z.B_f,after12=np.nanmean(delta[12:]),min_omit=min(om),max_omit=max(om),median90=gain.median(),wins=(gain>0).sum(),wins3=((pv.vs_f3)>0).sum(),E_C=(et[::2].prod()+et[1::2].prod())/2)
  for b,ix in draw.items():
   r['lo'+str(b)],r['hi'+str(b)]=np.quantile(np.nanmean(delta[ix],1),[.025/9,1-.025/9])
  out.append(r)
print('Replica R, BA J e Brier J su 18 combinazioni, controlli frequenza C e Brier su 9 combinazioni riusciti.')
df=pd.DataFrame(out).drop(columns='wins3')
df.to_csv('J1b_controllo.csv',index=False)
print(df.round(6).to_string(index=False))
