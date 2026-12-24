from pathlib import Path
src=Path('eq19/stat.py').read_text().replace("Path('eq19')","Path('eq19c')").replace("Path('tmp19')","Path('tmp19c')")
src=src[:src.index(' for A,B in ')]+" for A,B in [('CASSA','R149'),('CASSA','U109')]:"+src[src.index('\n  a,b=ret'):]
src=src.replace("('R149','U109')","('CASSA','R149')").replace("stats.modello=='R149'","stats.modello=='CASSA'").replace("stats.contro=='U109'","stats.contro=='R149'").replace("print('condizione economica EQ20'","print('cassa vs locale, storico'")
exec(src)
assert len(stats)==8
print(stats[['scenario','perimetro','contro','differenza','senza1','senza3','inf_estesa','sup_estesa']].to_string(index=False))
print(y.query("j==90")[['strategia','scenario','cagr','dd','ordini','costi','cassa','finale','oltre_volume','volume_zero']].to_string(index=False))
print(summary.query("versione=='volume' and scenario in ['base','congiunto']")[['scenario','modello','cagr','dd','mediana']])
v=pd.read_csv('eq19b/mesi.csv')
legs=pd.read_csv('eq19b/gambe.csv')
v['lordo_cassa']=legs.assign(r=legs.r_tr.where(legs.diretto,0)).groupby('mese').r.mean().to_numpy()
assert np.allclose(v[v.n==2].lordo_cassa,v[v.n==2].tr)
print('lordi',np.expm1(np.log1p(v[['lordo_cassa','tr']]).mean()*12))
print(legs.query('not diretto').groupby('n').r_tr.agg(['mean','median','count','min','max']))
print('positivi',legs.query('not diretto').r_tr.gt(0).sum())
for i,s in enumerate(sc):
 for k in ['CASSA','R149','U109']:
  if k!='CASSA':np.testing.assert_allclose(v[k+'_'+s],t[k][-1,i],atol=1e-12)
  v[k+'_'+s]=t[k][-1,i]
 v['delta_'+s]=np.log1p(v['CASSA_'+s])-np.log1p(v['R149_'+s])
q=v.groupby('n').agg(mesi=('mese','size'),ripiego=('tr','mean'),liquido=('lordo_cassa','mean'),delta_base=('delta_base','sum'),delta_stress=('delta_congiunto','sum'))
print(q)
out(q.reset_index(),'copertura')
out(v[['mese','n','usa1','usa2','eq1','eq2','tr1','tr2','tr','lordo_cassa']+[k+'_'+s for k in ['CASSA','R149','U109','delta'] for s in sc]],'mesi')
for i,s in enumerate(sc):
 for k in ['R149','U109']:
  d1=y.query('scenario==@s').pivot(index='j',columns='strategia',values='cagr')
  e=(d1.CASSA-d1[k])[:-1];print(s,k,e.median(),(e>0).sum())
print(pd.DataFrame(year,columns=['modello','anno','catalogo','mediana']).pivot(index='anno',columns='modello',values='catalogo'))
print(v.nsmallest(4,'delta_base')[['mese','n','CASSA_base','R149_base']])
