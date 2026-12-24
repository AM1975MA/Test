# Reuse the frozen P14 index construction, extending to all market days.
from pathlib import Path
import sys
src=Path('p14/build.py').read_text()
assert 'for t in weekly:' in src and 'markets.append(m);count=' in src
src=src[:src.index('   markets.append(m);count=')]+'''   markets.append(m)
 write(pd.DataFrame(markets).drop(columns=['members','fam']),area+'_daily')
build(sys.argv[1])
'''
src=src.replace("root=Path('p14')","root=Path('p16')").replace('for t in weekly:', 'for t in range(n):').replace('H=[1,2,5,10,20]','H=[2]')
exec(compile(src,'p14/build.py','exec'))
