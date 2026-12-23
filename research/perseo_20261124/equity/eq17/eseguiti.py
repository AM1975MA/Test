from pathlib import Path
src=Path('eq17/conti.py').read_text().split('for version,barfile,rules in')[0]
exec(src)
records=[]
run_source=run_source.replace('     if j==90 and s==0 and start==0:', '''     if s==0 and start==0:
      for zt in f:
       ix=zt['day'];ii=loc[zt['id']]
       if j==90 or not valid[ix,ii] or abs(zt['quantity'])>volume[ix,ii]:
        records.append([P['r'][j],days[ix],cat[zt['id']],zt['quantity'],zt['price'],zt['fee'],volume[ix,ii],valid[ix,ii],zt['stop']])
     if j==90 and s==0 and start==0:''')
version='rettificata';barfile='tmp17/barre.npz';rules=['G']
exec(run_source)
p=pd.DataFrame(records,columns='paniere data isin quote prezzo costo volume validata stop'.split())
ref=pd.read_csv('tmp17/conti_rettificata.csv').query("partenza==0 and regola=='G' and scenario=='base'").sort_values('paniere')
np.testing.assert_allclose(pd.DataFrame(rows).query("partenza==0 and scenario=='base'").sort_values('paniere').finale,ref.finale,atol=1.e-7,rtol=0)
p['symbol']=p['isin'].map(pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').symbol)
p.to_csv('tmp17/controllo_ordini.csv',index=False)
print(p[(p.paniere==0)&(abs(p.quote)>p.volume)].to_string(index=False))
print(p[~p.validata].symbol.value_counts().head(14))
