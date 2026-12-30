from common_k import *
import sys
if __name__=='__main__':
 q=json.loads((R/'gate01K.json').read_text())
 assert q['stage']=='ALFY-01K' and q['adv21']==1_000_000 and len(q['controls'])==3
 if '--require-02' in sys.argv or '--require-03' in sys.argv:
  raise SystemExit(2)
 print('ALFY-01K · official stages suspended')
