from pathlib import Path
src=Path('eq15/replica.py').read_text()
exec(src[:src.index('exec(code)')])
R=Path('eq16');T16=Path('tmp16')
r=np.load('tmp12/panieri_id.npy')
plans={k:np.load(T16/k/'plans_TR_D.npz')['plan'][r] for k in 'HC'}
cat=pd.Index(np.load('tmp15/prezzi.npz')['tickers'])
pa=pd.read_csv('et12/dati/piani.csv').query("market=='TR' and date<'2026-11-02'").reset_index(drop=True)
orig=np.stack([cat.get_indexer(pa['origin_'+i]) for i in 'ab'],axis=1)
assert pa.date.iloc[[89,101]].tolist()==['2025-09-03','2026-07-02']
z=np.load('tmp12/barre.npz');raw=z['raw'];pc0=z['pc'];med0=z['med']
allowed=np.unique(np.r_[orig.flatten(),np.load('tmp11/olc.npz')['ids'],np.load('esecuzione/C/olc.npz')['ids'],*[v[:,:,:2].astype(int).flatten() for v in plans.values()]])
allowed=allowed[(allowed>=0)&(allowed<1848)];assert not np.intersect1d(allowed,z['missing']).size
np.savez(T16/'olc.npz',ids=allowed,raw=raw[:,allowed],pc=pc0[:,allowed],med=med0[:,allowed])
del raw,pc0,med0
code=code.replace("B/'olc.npz'","T16/'olc.npz'").split(" initial_dist=")[0]
code+="""
 name='P';limits=limitsP;b=1
 gold=np.load(D/f'{tag}_P_0.npz');j0,b0,s0=gold['key'].T
 other='H' if tag=='C' else 'C'
 def at(k,j,e):return plans[k][j,e,:2].astype(int) if plans[k][j,e,6] else orig[e]
 touched=np.flatnonzero(np.any((plans[tag][:,:,6]+plans[other][:,:,6])>0,axis=0))
 srcids=P['ids'][:91,4].copy();srcalerts=P['alert'][:91,1].copy()
 for rule in ['H','C','NO','DOPPIO','H0','C0','NO0','DOPPIO0']:
  P['ids'][:91,4]=srcids;P['alert'][:91,1]=srcalerts
  for e in touched:
   sl=slice(P['ix'][e],P['ix'][e+1] if e+1<len(P['ix']) else n)
   for j in np.flatnonzero((plans[tag][:,e,6]+plans[other][:,e,6])>0):
    before=at(tag,j,e);h=at('H',j,e);c=at('C',j,e)
    after=orig[e] if rule.endswith('0') and e in [89,101] else {'NO':orig[e],'DOPPIO':h if set(h)==set(c) else orig[e],'H':h,'C':c}[rule.rstrip('0')]
    if set(before)==set(after):continue
    ids=P['ids'][j,4,sl];a=P['alert'][j,1,sl]
    assert (np.sort(ids,axis=1)==np.sort(before)).all(),(j,e,tag,before,ids[0])
    old,=set(before)-set(after);new,=set(after)-set(before)
    ids[ids==old]=new;a[a==old+1]=new+1
    assert (np.sort(ids,axis=1)==np.sort(after)).all()
  for j in range(91):
   for s in [0,3]:
    for start in ([0,48] if j==90 else [0]):
     row,nav,f,ac=test(b,j,s,m[start],n-1,'main')
     if start==0 and rule==tag:
      expected=gold['nav'][(j0==j)&(b0==1)&(s0==s)][0]
      np.testing.assert_allclose(nav[m],expected,atol=2e-6,rtol=0)
     row.update(catena=tag,regola=rule,partenza=start);results.append(row)
     if j==90 and s==0:
      for e in [89,101]:
       l,u=P['ix'][e:e+2];ix0=(f['day']>=l)&(f['day']<u)
       windows.append([tag,rule,start,days[l],days[u],nav[l],nav[u],nav[u]/nav[l]-1,ix0.sum(),f['fee'][ix0].sum()])
       if rule==tag and start==0:
        for t in f[ix0]:fills0.append([tag,days[t['day']],cat[t['id']],t['quantity'],t['price'],t['fee'],t['stop']])
  print(tag,rule,len(results),flush=True)
 return results,windows
"""
exec(code)
fills0=[];rows=[];wins=[]
for tag in 'HC':
 a,b=run(tag);rows+=a;wins+=b
pd.DataFrame(fills0,columns='ramo data isin quantita prezzo costo stop'.split()).to_csv(T16/'eseguiti.csv',index=False)
pd.DataFrame(wins,columns='catena regola partenza dal al iniziale finale rendimento ordini costi'.split()).to_csv(R/'episodi.csv',index=False)
df=pd.DataFrame(rows);df.to_csv(T16/'conti.csv',index=False)
s=[]
for (chain,start,stress,rule),g in df.groupby(['catena','partenza','scenario','regola']):
 x=g.set_index('paniere');y=df[(df.catena==chain)&(df.partenza==start)&(df.scenario==stress)&(df.regola==chain+('0' if rule.endswith('0') else ''))].set_index('paniere')
 d=(x.cagr-y.cagr).drop(0)
 s.append([chain,start,stress,rule,x.cagr[0],x.dd[0],x.ordini[0],x.cagr.drop(0).median(),d.median(),d.mean(),(d>1e-10).sum(),(d<-1e-10).sum(),(abs(d)<=1e-10).sum()])
v=pd.DataFrame(s,columns='catena partenza scenario regola cagr dd ordini mediana90 delta_mediana delta_medio meglio peggio pari'.split())
v.to_csv(R/'confronti.csv',index=False);print(v.query("partenza==0 and scenario=='base'").round(5).to_string(index=False))
