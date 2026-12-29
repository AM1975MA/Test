"""F05B. Tre celle aggiuntive per completare il disegno fattoriale."""
from pathlib import Path
src=Path(__file__).with_name('prova.py').read_text()
exec(src[:src.index('for g,(book,_,first')])
t=Path(__file__).with_name('motore.py').read_text()
for old,new in [('("C","P")','("C","P","PM","PR")'),('("C","R")','("C","R","RM","PR")'),
                ('("M","C")','("M","C","RM","PM")'),('"S","G")','"S","G","RM","PM","PR")')]:
    assert t.count(old)==1
    t=t.replace(old,new)
config={}
exec(t,config)
sim=config['prepara'](q,arrays,vol)
for g,(book,_,first,keep) in plans.items():
    with np.load(f'W31/privato/distanze/{g}_I.npz') as z:dyn=z[m][:,ix]
    for name in ['H','BP']:
        for sc in ['c1','c2','s1','s2']:
            for method in ['PM','PR','RM']:
                record('lungo',g,sc,name,method,book[name],dyn)
    info('OK',g,len(rows))
assert len(rows)==744
write('coppie',rows)
for key,ar in [('cn',dict(days=days,**navs)),('co',orders)]:np.savez_compressed(U/f'{m}_{key}.npz',**ar)
info('coppie',len(rows))
