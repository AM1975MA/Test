"""Archivio delle previsioni, con indici che corrispondono esattamente agli output ET24."""
from modelli import *
import zipfile,io
DOC="""ET25 · Previsioni giornaliere individuali e comuni. Ricerca retrospettiva.
Matrici derivate private. Codice in AM1975MA/Test, research/perseo_20261124/et/et25.
Per m=USA,EU,TR, m.npz contiene nomi, date, indici a base zero i e j, ottanti, esiti futuri
r e indicatori di continuità come ET24. i è l'apertura locale, j lo strumento. y non disponibile = NaN.
Ordine delle righe uguale a quello di ET24, che contiene le previsioni H, B e T.
m_h.npz per h=1,5,10,21 contiene singolo e comune, forma origine x modello x bersaglio.
I nuovi modelli sono L D V A K G U. Gli obiettivi sono probabilità di rialzo, rendimento semplice
lordo e valore assoluto. Le stime lineari di rendimento e modulo non sono vincolate. In alcuni casi
estremi, risultano impossibili. Non usarle come prezzi. train indica la numerosità dell'addestramento
singolo, endtr l'indice dell'ultima apertura di esito inclusa nel fit. train_pool per trimestre.
Il pacchetto a 21 sedute include anche m_B.npz della verifica ET25B solo a 21. singolo e comune sono
le stime di modulo W, WD, WK e WG. robusto contiene L, V e G con limite sulle variabili in previsione
e i tre bersagli originali. massimo indica la massima grandezza assoluta sui 19 residui normalizzati
prima del limite e colonna è il suo indice, da 0. Ci sono inoltre gli episodi 7→8 con velocità.
Il pacchetto a 10 sedute include anche la traccia della prima esecuzione numericamente meno precisa
se esiste la cartella iniziale, con sole righe diverse per ricostruire gli archivi originari.
"""
def pack():
    for horizon in [int(sys.argv[4])] if len(sys.argv)>4 else [1,5,10,21]:
        hs=[horizon]
        path=DEST.parent/('Perseo_ET25_Previsione_%s.zip'%horizon)
        with zipfile.ZipFile(path,'w') as z:
            def add(name,data):
                info=zipfile.ZipInfo(name,(2026,12,14,0,0,0))
                z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=3)
            add('LEGGIMI.txt',DOC)
            if 21 in hs:add('episodi78.csv.gz',(DEST/'episodi78.csv.gz').read_bytes())
            elif 10 in hs and Path('iniziale').exists():
                for f in sorted(Path('iniziale').glob('*')):
                    if f.is_file():add(f.as_posix(),f.read_bytes())
            for m in MK:
                d,names,cl,op=dati(m)
                ix=np.load(OUT/f'{m}_indici.npy')
                with np.load(OUT/f'{m}_pannello.npz') as a:
                    buf=io.BytesIO()
                    np.savez(buf,dates=d.values,names=names.to_numpy().astype(str),**{k:a[k][ix] for k in ['i','j','prev','state','clean','past','rM']+['r'+str(h) for h in hs]})
                    add(m+'.npz',buf.getvalue())
                for h in hs+(['B'] if 21 in hs else []):
                    fname=f'{m}_{h}.npz'
                    add(fname,(DEST/fname).read_bytes())
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            for m in MK:
                for h in hs+(['B'] if 21 in hs else []):
                    fname=f'{m}_{h}.npz'
                    assert z.read(fname)==(DEST/fname).read_bytes()
        print(path,path.stat().st_size)
if __name__=='__main__':pack()
