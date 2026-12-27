from pathlib import Path
src=Path('W10/conto.py').read_text()
a=src.index('        if reb and all(')
b=src.index('            if intere:\n                # A parità',a)
src=src[:a]+'''        if reb:
            force=True
            union=sorted(tar.keys()|pos.keys())
            if not all(np.isfinite(pc[k,j]) and pc[k,j]>0 for j in union):
                retry+=1
                continue
            before=cash+sum(num*pc[k,j] for j,num in pos.items())
            target={j:floor(.95*before*tar.get(j,0.)*f/pc[k,j]) for j in union}
            if liquid:
                for j in union:
                    old=pos.get(j,0.)
                    if target[j]>old and not (med[k,j]*pc[k,j]>=100000 and np.count_nonzero(vols[k-20:k,j]>0)>=18):
                        target[j]=old
                        illiquid+=1
            if volume:
                for j in union:
                    old=pos.get(j,0.)
                    limit=floor(volume*med[k,j]) if np.isfinite(med[k,j]) else 0
                    if target[j]>old+limit:
                        target[j]=old+limit
                        blocked+=1
            success=all(obs[k,j] for j in union if target[j]!=pos.get(j,0.))
            amount=[(target[j]-pos.get(j,0.))*op[k,j] for j in union if target[j]!=pos.get(j,0.)]
            if not success or cash<sum(x+1+abs(x)*rate for x in amount):
                retry+=1
            else:
'''+__import__('textwrap').indent(src[b:src.index('        for j in sorted(pos):',b)],'    ')+src[src.index('        for j in sorted(pos):',b):]
src=src.replace('if volume and delta>0:', 'if False:').replace('nominale=None):','nominale=None,liquid=False,vols=None):').replace('cash=10000.', 'retry=illiquid=0\n    cash=10000.').replace('dtype=FILL),blocked','dtype=FILL),blocked,retry,illiquid')
src=src.replace('if not all(np.isfinite(pc[k,j]) and pc[k,j]>0 for j in union):\n                retry+=1\n                continue','assert all(np.isfinite(pc[k,j]) and pc[k,j]>0 for j in union)')
a=src.index('                    if False:');b=src.index('                    if abs(delta*px)',a)
src=src[:a]+src[b:]
Path('W13/conto13.py').write_text(src.replace('W10. Conto','W13. Conto'))
