"""Rapporto privato offline. Richiede i file delle simulazioni."""
import csv, json,base64
import numpy as np
from pathlib import Path
def rows(n,dir='g4'):
    with open(dir+'/'+n+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
D={n:rows(n) for n in ('attribuzione','lati','conti','rotazioni','concentrazione','rischio_beneficio','panieri','bande','verifica_rischio','previsione')}
D['abbinamenti']=rows('abbinamenti','g4priv')
D['riga']=[{k:v[k] for k in ('area','scenario','voce','euro_o_usd','ordinari_pp','forti_log','stallo_delta','comprato')} for v in rows('esclusioni') if v['tipo']=='evento']
for m in ['TR','USA','EU']:
    with np.load(f'g4priv/{m}_FULL_prove.npz') as f, np.load(f'sim8/{m}_mercato.npz') as e:
        D[m]=dict(d=e['days'].astype('datetime64[D]').astype(str).tolist(),mo=e['mo'].tolist())
        for s in ('c1','c2','s1','s2'):
            for r in 'ZW':
                a=f[s+r];D[m][s+r]=a.round(3).tolist()
                v=next(x for x in D['conti'] if (x['area'],x['scenario'],x['metodo'])==(m,s,r))
                assert abs(float(v['finale'])-a[-1])<.001 and len(a)==len(e['days'])
html=Path('g4/pagina.html').read_text()
img=base64.b64encode(Path('out/Perseo_G4_caso.png').read_bytes()).decode()
Path('out/Perseo_G4.html').write_text(html.replace('@@IMG@@',img).replace('@@DATA@@',json.dumps(D,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')))
