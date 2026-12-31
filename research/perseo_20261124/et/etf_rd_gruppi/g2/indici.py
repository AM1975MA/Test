"""Sintesi per il deposito condiviso. I CSV analitici sono nel pacchetto di replica."""
from base import *
periods=['intero','ordinari22','forti13','2022-24']
def get(k):
    z=pd.read_csv('g2/'+k+'.csv')
    return z[z.periodo.isin(periods)]
z=get('eventi')
save(z[['area','titolare','periodo','metodo','scenario','n','proposte','cambi','costo','netto','senza_tre']].query('titolare!="Zq"'),'economia')
b=get('bande')
save(b.query('blocco==13 & titolare!="Zq" & (periodo=="intero" | famiglia!="mantenimento")'),'intervalli')
a=get('apprendimento')
save(a.query('su=="proposte"'),'stime')
# Verifiche di invarianza della contabilità, delle unità di misura e dei termini.
k=get('alternativa')
np.testing.assert_allclose(k.vendita+k.acquisto,k.netto,rtol=0,atol=1.e-6)
np.testing.assert_allclose(k.riduzione+k.scelta+k.aggiunta+k.non_appaiati,k.netto,rtol=0,atol=1.e-6)
assert get('panieri').gruppo.nunique()==30
assert (pd.read_csv('g2/monte.csv').byte_diversi_matrici==0).all()
assert z.query('titolare=="G1" & area=="TR" & periodo=="intero"').netto.max()<0
print('OK')
