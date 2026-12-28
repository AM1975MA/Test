"""W26B. I dati dei segnali sono privati, conservati separatamente."""
from settori import *
a=pd.read_csv(P/'settori.csv.gz',float_precision='round_trip')
src=pd.read_csv(Path(__file__).parent/'origini/privato/segnali.csv.gz',float_precision='round_trip')
assert len(src)==92434 and not src.duplicated(['area','mese','ticker']).any()
src=src.merge(cat.rename(columns={'market':'area'}),on=['area','ticker'],validate='m:1',how='left')
src=src.merge(a[['area','mese','apertura']].drop_duplicates(),on=['area','mese'],validate='m:1')
assert (src.date<src.apertura).all() and (src.known<src.date).all() and (src.score_date<src.date).all()
assert len(src)==92434 and src.tema.notna().all()
np.testing.assert_allclose(src.FULL,src.RETURN*.475+src.HYBRID*.525,atol=1.e-12,rtol=0.)
scores=['RETURN','HYBRID','FULL']
res=[]
for g in G:
 u=src.loc[(src.tema=='') & (True if g=='FULL' else src[g]),['area','mese','settore']+scores].copy()
 u[scores]=u.groupby(['area','mese'])[scores].rank(method='average',pct=True)
 res.append(u.groupby(['area','mese','settore'])[scores].max().reset_index().assign(g=g))
k=['area','mese','settore','g']
b=a.merge(pd.concat(res),on=k,how='left',validate='1:1')
assert len(b)==len(a)
b.to_csv(P/'settori_B.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.17g')
print(b[b.t>=24].groupby('area').FULL.agg(['count','size']))
