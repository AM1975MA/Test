"""ETF-RD-02. Verifica gli indici ed ET165 dai tre aggregati della revisione congelata.
Da una copia locale di Test con storia. python docs/perseo/riesame_totale/verifica.py
Opzione --blobs per una directory contenente i file originali con il rispettivo hash Git come nome.
--scrivi per rigenerare ET165_sensibilita.csv. Python >= 3.10 e NumPy.
"""
from pathlib import Path
import numpy as np
import csv, subprocess, hashlib, io, argparse
from collections import Counter

root = Path(__file__).resolve().parent
def table(path):
    with (root/path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def verify():
    objs = sum([table(f'Fonti_{i}.csv') for i in range(1,7)], [])
    refs = table('Rami.csv')
    assert len(objs) == len({row['blob'] for row in objs}) == 3764
    assert len(refs)==506 and len({r['commit'] for r in refs})==499
    assert {r['commit'] for r in objs} <= {r['commit'] for r in refs}
    assert Counter(o['formato'] for o in objs) == {'.md':2712,'.pdf':43,'.json':502,'.csv':382,'.py':120,'.txt':1,'.yml':4}
    cols=table('Variabili.csv')
    assert Counter(row['modulo'] for row in cols)=={'Return125':125,'Tail60':60,'Hybrid42':42,'OLC08-F':18,'Alfy':16}
    overlap=[c['variabile'] for c in cols if c['modulo']=='Return125' and 'VOLRISK' in c['controllo'] and 'LIQUIDITY' in c['controllo']]
    assert len(overlap)==3,overlap
    assert sum(r['coerenza descrittiva']=='segno diverso' for r in table('Famiglie46.csv'))==19
    assert len(table('OLC72.csv'))==12 and all(float(t['ci95_low'])<=0<=float(t['ci95_high']) for t in table('OLC72.csv'))
    z=table('ET80B.csv')
    assert sum(int(t['n']) for t in z if t['model']=='full')==166
    assert sum(int(t['change']) for t in z if t['model']=='no2')==159
    u=table('U92_33.csv')
    unique=[(a,r['feature']) for r in u for a in ('USA','EU','TR')
            if np.prod([float(w) for w in r[a+' IC95sim residuo'].strip('[]').split(',')])>0]
    assert len(u)==33 and unique==[('USA','eff_63_vs_cluster')]
    assert len(table('U92_azioni.csv'))==72
    return objs

def et165(objs, folder):
    original=table('ET165.csv')
    rows=[]
    for area in ('USA','EU','TR'):
        o,=[o for o in objs if o['file'].endswith('et165/ablation_'+area+'.csv')]
        raw=((folder/o['blob']).read_bytes() if folder else
             subprocess.check_output(['git','show',o['commit']+':'+o['file']],cwd=root))
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==o['blob']
        data=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        labels=['base']+list(map(str,range(3,12)))
        groups=[sorted((r for r in data if r['feature']==k),key=lambda r:int(r['j'])) for k in labels]
        assert len(data)==340 and len(set(t['j'] for t in groups[0]))==34
        assert all([(t['n'],t['j']) for t in g]==[(t['n'],t['j']) for t in groups[0]] for g in groups)
        vals=np.array([[float(r['total']) for r in g] for g in groups])
        n=np.array([int(t['n']) for t in groups[0]])
        y=vals-vals[:1]
        delta=y.sum(1)/n.sum()
        expected=[r for r in original if r['area']==area]
        def boot(seed,num,block):
            rng=np.random.default_rng(seed)
            starts=rng.integers(0,34,(num,(33+block)//block,1))
            ix=((starts+np.arange(block))%34).reshape(num,-1)[:,:34]
            # Ogni replica conserva insieme base e alternative. Pesi per sedute valutabili.
            w=np.zeros((num,34),float)
            np.add.at(w,(np.arange(num)[:,None],ix),1)
            return (w@y.T)/(w@n)[:,None]
        ci=np.quantile(boot(2165,2000,3),[.025,.975],axis=0)
        obs=np.stack([vals.sum(1)/n.sum(),delta,*ci],axis=1)
        assert np.allclose(obs,[[float(t[key]) for key in ('AUC','delta','inf95','sup95')] for t in expected],rtol=0,atol=1.e-7)
        for block in (3,6):
            # Analisi post hoc. Correzione Bonferroni entro ciascuna famiglia di 9 x 3.
            q=.025/27
            lo,hi=np.quantile(boot(310026,100000,block),[q,1-q],axis=0)
            for i,t in enumerate(expected[1:],1):
                loo=(y[i].sum()-y[i])/(n.sum()-n)
                rows.append([area,t['aggiunta'],block,delta[i],lo[i],hi[i],loo.min(),loo.max(),t['fonte']])
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--blobs',type=Path)
    p.add_argument('--scrivi',action='store_true')
    a=p.parse_args()
    result=et165(verify(),a.blobs)
    header=['mercato','aggiunta','blocco','delta AUC','inf Bonf. 27','sup Bonf. 27','min senza 1 mese','max senza 1 mese','fonte']
    if a.scrivi:
        with (root/'ET165_sensibilita.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(header)
            w.writerows(result)
    else:
        z=table('ET165_sensibilita.csv')
        assert len(z)==len(result)
        for r,t in zip(result,z):
            a=list(t.values())
            assert a[:2]==r[:2] and a[-1]==r[-1]
            assert np.allclose(np.array(a[2:-1],float),r[2:-1],atol=1e-8,rtol=0)
    print('OK. 30 righe replicate. Sensibilità con bande che escludono lo zero',[(r[0],r[1],r[2]) for r in result if r[4]*r[5]>0])
