from archivi_f01 import *
# Dati di controllo congelati e costi per gli stessi ordini, senza ricampionare i segnali.
a=[]
for i in ['', 'B','C']:
    x=pd.read_csv(directory(40)/('universi'+i+'.csv.gz'));x.metodo=(i+'_' if i else '')+x.metodo;a.append(x)
pd.concat(a).to_csv(Q/'operativita.csv.gz',index=False,float_format='%.14g',compression=dict(method='gzip',mtime=0))
for i,j in [('griglia','configurazioni'),('precedente','panieri_intero'),('errore8','affidabilita')]:
    assert (P/(i+'.csv')).read_bytes()==(directory(40).parent/(j+'.csv')).read_bytes()
for r in pd.read_csv(P/'griglie_storiche.csv').itertuples():
    assert hashlib.sha256((P.parent/r.file).read_bytes()).hexdigest()==r.impronta
