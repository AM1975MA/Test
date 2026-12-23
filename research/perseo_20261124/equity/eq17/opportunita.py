from inventario import *
# Scelte storiche archiviate, confronto al lordo degli attriti tra piani.
src=Path('eq16/mercato.py').read_text().split('eligible=np.array(')[0]
src=src.replace("R=Path('eq16');T=Path('tmp16')","R=Path('eq17');T=Path('tmp17')").replace("tmp12/barre.npz","tmp17/barre.npz").replace("raw=carica('TR')","raw=dict(np.load(T/'TR2.npz'))")
exec(src)
rows=[]
for t,(k,l) in enumerate(zip(m0,np.r_[m0[1:],m[-1]])):
 prior=k+off-1
 valid_pre=np.isfinite(raw['close'][prior]);elig=pre(k);v=ret(k,l)
 assert np.isfinite(v[elig]).all()
 mom=[raw['close'][prior]/raw['close'][prior-h]-1 for h in (21,63,126)]
 for j,mask in enumerate(masks):
  pool=np.flatnonzero(elig&mask)
  assert len(pool)>=10
  choices=[ids[j,k]]
  prepool=np.flatnonzero(mask&(cnt[prior]-cnt[prior-126]>=100)&valid_pre&(np.isnat(date0)|(date0<=days[k].to_datetime64())))
  for s in mom:
   cand=prepool[np.isfinite(s[prepool])];assert len(cand)>=2
   choices.append(cand[np.lexsort((cand,-s[cand]))[:2]])
  scores=np.sort(v[pool]);cut=scores[-int(np.ceil(len(scores)/10))];top=scores[scores>=cut]
  for strategy,pick in zip(['H','M21','M63','M126'],choices):
   ranks=np.searchsorted(scores,v[pick],side='right')/len(scores)
   # Solo il confronto storico usa le aperture note alla formazione per costruire il paniere EQ16.
   rows.append([r[j],days[k],days[l],hist[prior],strategy,*names[pick],len(pool),np.mean(v[pool]),cut,np.mean(top),np.mean(v[pick]),np.mean(ranks),np.sum(ranks>=.9),sum(~elig[pick])])
df=pd.DataFrame(rows,columns='id dal al noto strategia isin1 isin2 n universo p90 top10 coppia rango hit fuori'.split());assert (df.noto<df.dal).all()
df.to_csv(T/'opportunita.csv',index=False)
out=[]
for year,h in [('2020-23',df[df.dal.dt.year<2024])]+[(str(year),df[df.dal.dt.year==year]) for year in range(2024,2027)]+[('2025-26',df[df.dal.dt.year>=2025])]:
 for name,g in h.groupby('strategia'):
  q=g[g.id==0];u=g[g.id!=0].groupby('id').hit.mean()/2;ref=h[(h.id!=0)&(h.strategia=='H')].groupby('id').hit.mean()/2
  out.append([year,name,len(q),q.hit.sum(),q.hit.mean()/2,q.rango.mean(),q.coppia.mean(),q.universo.mean(),q.top10.mean(),u.median(),(u>ref).sum(),q.fuori.sum()])
x=pd.DataFrame(out,columns='periodo strategia mesi centri hit10 rango lordo_medio universo_medio decile_medio hit90 meglio_H fuori'.split())
x.to_csv(R/'opportunita.csv',index=False);print(x.round(4).to_string(index=False))
