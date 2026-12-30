from core_i import *
import sys
if __name__=='__main__':
 ready()
 g=json.loads((R/'gate01I.json').read_text())
 assert len(g['controls'])==3 and g['adv21']==1000000
 assert not g['allow_02'] and not g['allow_03']
 if '--verify' in sys.argv:
  for line in Path('SHA256.txt').read_text().splitlines():
   assert sha(line[66:])==line[:64],line[66:]
  print('verified')
 print('official stages suspended')
 if any(x in sys.argv for x in ['--require-02','--require-03']):sys.exit(2)
