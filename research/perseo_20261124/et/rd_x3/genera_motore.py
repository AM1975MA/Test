from pathlib import Path
src=Path('fonte/x1/motore.py').read_text()
assert src.count('pc[k,j]*1.02')==3
src=src.replace('alloca=None):','alloca=None,margine_asta=None,traccia=None):')
src=src.replace('pc[k,j]*1.02','pc[k,j]*(1.02+margine_asta[k-1,j])')
src=src.replace('            for j in sorted(target,key=lambda j:(target[j]>', '''            if traccia is not None:
                for j,qta in qty.items():
                    traccia.append((k,j,qta,pc[k,j]*(1.02+margine_asta[k-1,j])))
            for j in sorted(target,key=lambda j:(target[j]>''')
assert src.count('traccia.append')==1
Path('x3/motore.py').write_text(src)
