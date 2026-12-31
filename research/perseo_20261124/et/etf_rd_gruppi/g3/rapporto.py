"""Genera un rapporto autonomo dai saldi simulati e dalle tabelle. Nessun prezzo o ticker in uscita."""
import json,csv
from pathlib import Path
import numpy as np
def csvdata(k):return list(csv.DictReader(open('g3/'+k+'.csv')))
data={'res':csvdata('quadro'),'halves':csvdata('panieri'),'limits':[x for x in csvdata('intervalli') if x['n']=='72' and x['blocco']=='6'],'caps':[x for x in csvdata('capienza') if x['periodo']=='intero'],'ann':csvdata('annuali')}
for m in ('TR','USA','EU'):
    with np.load('sim8/'+m+'_mercato.npz') as e:
        out={'d':e['days'].astype('datetime64[D]').astype(str).tolist(),'mo':e['mo'].tolist()}
    for tag in ('conto','tassi','exec','liq'):
        with np.load('g3priv/'+m+'_FULL_'+tag+'.npz') as z:
            for t in z.files:
                if len(t)==3 and t[:2] in ('c1','c2','s1','s2'):
                    out[t]=np.round(z[t],2).tolist()
    assert len(out)==78
    data[m]=out
src=Path('g3/pagina.html').read_text()
Path('out').mkdir(exist_ok=True)
Path('out/Perseo_G3.html').write_text(src.replace('/*DATI*/',json.dumps(data,separators=(',',':'),allow_nan=False)))
