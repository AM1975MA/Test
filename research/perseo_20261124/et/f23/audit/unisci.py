"""Unione di controlli distinti e verifica di coerenza con le tracce correnti."""
import csv,hashlib,sys
from pathlib import Path
assert __debug__
AREE=('TR','USA','EU')
USCITE=('totali.csv','misure.csv')

def firma(src,dest,m):
    nomi=[src/f'{m}_{f}.npz' for f in ('azioni','limiti','nav','ordini')]
    nomi+=[src/f'{m}_esiti.csv']
    nomi+=[dest/f for f in USCITE]
    return ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in nomi)

def unisci(src,tmp,dest):
    chiavi='ZgHABCDE'
    scenari=('c1','c2','s1','s2')
    righe={k:[] for k in USCITE}
    for m in AREE:
        d=tmp/m
        assert firma(src,d,m)==(d/'firma.txt').read_text(encoding='ascii'),m
        for nome in USCITE:
            with (d/nome).open(encoding='utf-8',newline='') as f:
                r=list(csv.DictReader(f))
            assert all(x['area']==m for x in r)
            if nome=='totali.csv':
                assert [x['regola'] for x in r]==list(chiavi)
                assert sum(int(x['coppie']) for x in r)==128*21
                for x in r:
                    assert int(x['conti'])==int(x['esiti_csv'])==128 and int(x['errori'])==0
                    assert int(x['eventi'])==sum(int(x[k]) for k in ['ferme','quarto','meta','tre_quarti','intere'])
                    assert float(x['errore_max'])<=1e-7
            else:
                assert [(x['scenario'],x['regola']) for x in r]==[(s,k) for s in scenari for k in chiavi]
            righe[nome].extend(r)
    dest.mkdir(exist_ok=True,parents=True)
    for nome,rows in righe.items():
        with (dest/nome).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    r=righe['totali.csv']
    print({k:sum(int(x[k]) for x in r) for k in ('conti','saldi','ordini','eventi','ferme','quarto','meta','tre_quarti','intere','coppie','errori')})
    print('errore_max',max(float(x['errore_max']) for x in r))

if __name__=='__main__':unisci(*map(Path,sys.argv[1:]))
