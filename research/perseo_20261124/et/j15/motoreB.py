from pathlib import Path
src=Path('eq10/motore.cpp').read_text()
src=src.replace('int monthly) {','int monthly, int branch) {').replace('double old[2]={held.x','const Pair prior=held; double old[2]={held.x')
src=src.replace('double barrier=ref*(1.-d);','''bool have=prior.weight(j)>0;
            if((branch==1 && !have)||(branch==2 && have))d=.055;
            double barrier=ref*(1.-d);''')
assert src.count('int branch')==src.count('const Pair prior')==src.count('bool have')==1
Path('privB/motore.cpp').write_text(src)
