from core import *
a=pd.concat([pd.read_csv(x) for x in sorted(P.glob('ledger*.csv'))])
assert len(a)==4912 and a.errore.max()<1e-6 and a.cassa_min.min()>=-1e-6
save(a.groupby(['area','gruppo']).agg(conti=('ordini','size'),distinti=('impronta','nunique'),scarto_massimo=('errore','max'),cassa_min=('cassa_min','min'),code_massime=('in_coda','max')).reset_index(),'contabilita')
