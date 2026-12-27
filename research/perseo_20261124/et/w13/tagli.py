"""Perturbazione dei rendimenti futuri sui segnali comuni (condizionata ai piani storici)."""
from pathlib import Path
src=Path('W13/prova.py').read_text()
src=src[:src.index(' for key in keys:\n  tag=')]+"""
 print(m,'ok',flush=True)
for m in ['TR','USA','EU']:run_area(m)
"""
src=src.replace('    small=build(clock,pp,cut+1)', '''    # Con i dati dal giorno di taglio compreso sostituiti, i bersagli di quel mattino non devono cambiare.
    # Per evitare copie del pannello completo si alterano in posto solo le colonne delle coppie.
    cols=np.unique(pp);future=clock>cut
    old=[]
    for array,k in [(lr,offset+cut),(pesi.l,offset+cut),(pesi.mom,offset+cut-1),(q["C"],cut),(q["low_observed"],cut),(q["width"],cut+1),(q["recover"],cut+1)]:
     old.append((array,k,array[k:,cols].copy()))
     array[k:,cols]=False if array.dtype.kind=='b' else -999.
    alt=pp.copy();alt[future]=np.array([0,1])
    small=build(clock,alt,cut+1)
    for array,k,block in old:array[k:,cols]=block''')
exec(compile(src,'tagli','exec'))
