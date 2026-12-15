from base import *
import io,zipfile,hashlib
text="""Perseo ET26 e ET27, dicembre 2026. Archivio privato di stime retrospettive sui singoli strumenti.
Lettura con numpy.load(..., allow_pickle=False) dei file NPZ estratti. Indici da 0.
USA, EU, TR.npz contengono il calendario dates, i codici names e i record di verifica.
Sulla riga k, dates[i[k]] è l'apertura di riferimento, names[j[k]] lo strumento. Gli esiti
r1, r5, r10, r21 sono i rendimenti semplici fra due aperture, rM fra le prime aperture di
due mesi successivi (usare fo a 21), NaN se mancanti. Le righe di stima sono nello stesso ordine.
MERCATO_TEST_ORIZZONTE.npz contiene fo[riga,modello,obiettivo], probabilità di rialzo e rendimento semplice.
nt è il numero di esiti noti in stima e end l'indice dell'ultima scadenza usata (-1 se stima assente).
ET26 modelli P V R A L. ET27 modelli L M X Sem Dur Size Cred M1 X1 Caso. Caso è disponibile solo
per XLK, SPY, XLF e XLU. I due L hanno diverse origini di stima. date.csv.gz su Test contiene
la cronologia delle fonti. sim.npy nel secondo pacchetto contiene le correlazioni medie per paniere.
Assi della matrice sim: replica (0 reale, 1..499 segni casuali), USA/EU/TR, VR VA RV RA AV AR Vf Rf Af,
lag 1..21. f è il log rendimento successivo da chiusura a chiusura. Tutti gli altri esiti sono tra aperture.
Nessuna azione sul portafoglio. Istruzioni, definizioni, codice e tabelle sono in
https://github.com/AM1975MA/Test/tree/research/perseo-et-20261214/research/perseo_20261124/et/et26
"""
for hs in [(1,5),(10,21)]:
    path=OUT.parent/('Perseo_ET26_ET27_%s_%s.zip'%hs)
    with zipfile.ZipFile(path,'w') as z:
        def add(name,data):
            info=zipfile.ZipInfo(name,(2026,12,15,0,0,0))
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=2)
        add('LEGGIMI.txt',text)
        if 21 in hs:add('sim.npy',(OUT/'sim.npy').read_bytes())
        for m in MK:
            d,names,_=raw(m);ix=np.load(IN24/f'{m}_indici.npy')
            with np.load(IN24/f'{m}_pannello.npz') as data:
                buf=io.BytesIO()
                np.savez(buf,dates=d.values,names=names.to_numpy().astype(str),**{k:data[k][ix] for k in ['i','j']+['r'+str(h) for h in hs]+(['rM'] if 21 in hs else [])})
                add(m+'.npz',buf.getvalue())
            for h in hs:
                for t in (26,27):
                    name=f'{m}_{t}_{h}.npz'
                    add(name,(OUT/name).read_bytes())
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            data=z.read(name)
            if (OUT/name).is_file():assert data==(OUT/name).read_bytes()
    print(path,path.stat().st_size,hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),flush=True)
