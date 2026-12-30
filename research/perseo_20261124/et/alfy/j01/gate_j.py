import sys
from common_j import *
from confirm_j import verified
if __name__=='__main__':
 verified()
 gate=json.loads((R/'gate01J.json').read_text())
 assert len(gate['controls'])==3 and gate['adv21']==1000000 and not gate['allow_02'] and not gate['allow_03']
 if '--verify' in sys.argv:
  for line in Path('SHA256.txt').read_text().splitlines():
   assert digest(line[66:])==line[:64],line[66:]
  print('verified')
 print('official stages suspended')
 if any(s in sys.argv for s in ['--require-02','--require-03']):sys.exit(2)
