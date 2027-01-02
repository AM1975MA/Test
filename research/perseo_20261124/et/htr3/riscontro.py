"""Ricalcolo da ordini e quote. Il confronto non usa i campi di attribuzione di vendite.py."""
from base import *
r=pd.read_csv(P/'richieste.csv',float_precision='round_trip').query("tipo!=1")
e=pd.read_csv(P/'episodi.csv',float_precision='round_trip').set_index('id')
x=pd.read_csv(P/'tentativi.csv',float_precision='round_trip')
ref=pd.read_csv(out/'esiti.csv').set_index('serie')
rows=[]
assert len(x)==len(r)==7531 and set(x.id)==set(e.index)
keys=['serie','data','strumento','richiesta','eseguita']
x1=x.sort_values(keys).reset_index(drop=True);r1=r.sort_values(keys).reset_index(drop=True)
assert x1[keys].equals(r1[keys])
np.testing.assert_allclose(x1.netto,r1.eseguita*r1.prezzo-r1.commissioni,atol=1.e-7,rtol=0)
assert all((x.turno==x.groupby('id').cumcount()+1))
assert all(x.iniziale-x.groupby('id').eseguita.cumsum()==x.residua)
assert all(x.richiesta-x.eseguita==x.residua)
for tag,d in x.groupby('serie'):
 fr,rate,slip=params(tag.split('_')[2])
 y=d.groupby('id',sort=False)
 z=y[['eseguita','netto','dividendi']].sum()
 p=y.riferimento.first()
 theo=(z.eseguita*p*np.where(y.tipo.first()=='stop',1-slip,1)*(1-rate)-(z.eseguita>0).astype(int))
 delta=theo-z.netto-z.dividendi
 maxerr=max(abs(delta-e.loc[z.index,'extra']))
 assert maxerr<1.e-6
 a,b=ref.loc[tag,['extra','costo_totale']]
 est=(p*z.eseguita-z.netto-z.dividendi).sum()
 assert abs(a-delta.sum())<1.e-6 and abs(est-b)<1.e-6
 rows.append(dict(serie=tag,episodi=len(z),scarto_massimo=maxerr,scarto_extra=abs(a-delta.sum()),scarto_costo=abs(est-b)))
write(pd.DataFrame(rows),out/'riscontro.csv')
print(len(e),len(x),len(rows),max(r['scarto_massimo'] for r in rows))
