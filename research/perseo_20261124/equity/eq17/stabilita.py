from inventario import *
rng=np.random.default_rng(17261223)
ops=[]
for tag in 'HCQFG':
 p=pd.read_csv(Path('tmp16')/f'proposte_{tag}.csv' if tag in 'HC' else T/tag/'proposte.csv')
 p=p[p.replica==0]
 for d in ['2025-09-03','2026-07-02']:
  q=p[(p.market=='TR')&(p.date==d)]
  if q.empty:
   q=pd.read_csv('tmp16/proposte_C.csv').query("market=='TR' and replica==0 and date==@d")
  if not len(q):continue
  x=q.iloc[0]
  prior=p[(p.end<d[:7]+'-01')&p.net.notna()].copy()
  prior['local']=prior.market.eq('TR').astype(int)
  grouped=prior.assign(n=1,lv=prior['local']*prior.win,lb=prior['local']*prior.bias).groupby('month')[['n','win','bias','local','lv','lb']].sum().values
  def calc(w):
   n,v,b,l,lv,lb=(w@grouped).T
   return .5*((v+1)/(n+2)+(lv+1)/(l+2)),x.pred+.5*(b/n+lb/l)
  a=len(grouped);pr,g=calc(np.ones(a));freq,gain=calc(rng.multinomial(a,np.full(a,1/a),size=5000));op,og=calc(np.ones((a,a))-np.eye(a))
  assert prior.end.max()<d[:7]+'-01'
  if tag!='H' or d!='2025-09-03':np.testing.assert_allclose([pr,g],[x.prob,x['mean']],atol=1e-10)
  ops.append([tag,d,cat.loc[x.a,'symbol'],cat.loc[x.b,'symbol'],len(prior),a,prior['local'].sum(),prior.end.max(),pr,*np.quantile(freq,[.025,.975]),g,*np.quantile(gain,[.025,.975]),np.mean((gain>0)&(freq>.5)),np.sum(((op>.5)&(og>0))!=((pr>.5)&(g>0))),pr>.5 and g>0])
b=pd.DataFrame(ops,columns='base data a b n mesi tr ultimo_esito freq f025 f975 vantaggio g025 g975 entrambi cambi_omissione supera'.split())
print(b.round(5).to_string(index=False));b.to_csv(R/'stabilita.csv',index=False)
# Intervalli appaiati per la frequenza e il rendimento descrittivo della prima coppia. Blocchi circolari di 3 mesi.
u=pd.read_csv(T/'opportunita.csv').query("id==0 and dal>='2025-01-01'")
ds=[]
for var in ['hit','coppia']:
 z=u.pivot(index='dal',columns='strategia',values=var)/(2 if var=='hit' else 1)
 n=len(z);ix=((rng.integers(0,n,(5000,(n+2)//3,1))+np.arange(3))%n).reshape(5000,-1)[:,:n]
 for col in ['M21','M63','M126']:
  diff=(z[col]-z.H).to_numpy()
  ds.append([var,col,diff.mean(),*np.quantile(diff[ix].mean(1),[.025,.975])])
pd.DataFrame(ds,columns='metrica confronto media p025 p975'.split()).to_csv(R/'intervalli.csv',index=False)
