"""Indice leggibile a 21 sedute, percentuali relative all'errore del rispettivo controllo."""
from comune import *
a=pd.read_csv(RES/'strumenti21.csv.gz')
b=pd.read_csv(RES/'transizioni_etf.csv.gz')
k=['market','ticker']
c=a[k+['n','mesi']].copy()
for code,tema in [('CB','insieme'),('PB','fase'),('OB','stato'),('TO','moto')]:
    for met in ['Brier','MSE']:
        c[tema+'_'+met+'_pct']=(100*(1-a[code[0]+'_'+met]/a[code[1]+'_'+met])).round(4)
c['banda_direzione_min_x1000']=(1000*a.CB_Brier_lo).round(4)
c['banda_direzione_max_x1000']=(1000*a.CB_Brier_hi).round(4)
c['esito']=np.select([a.n==0,a.mesi<36,a.filter(like='_candidato').any(axis=1)],
                        ['nessun esito','meno di 36 mesi','da confermare'],default='nessun vantaggio robusto')
z=b.loc[b.tr==78,k+['n','past','fut','up']].copy()
z.columns=k+['n78','passato_3_pct','futuro_21_pct','rialzi_21_pct']
for k0 in z.columns[-3:]:z[k0]=(100*z[k0]).round(4)
c=c.merge(z,on=k,how='left',validate='1:1')
c['n78']=c.n78.fillna(0).astype(int)
assert len(c)==2083 and c.n78.sum()==43151
salva(c,'indice21.csv')
