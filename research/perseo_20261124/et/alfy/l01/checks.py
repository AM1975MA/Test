from core import *
def green():
 verify()
 f=json.loads((R/'confirmed.json').read_text())
 assert len(f)==4 and all(digest(a)==b for a,b in f.items())
 assert pd.read_csv(R/'confirmation.csv').p.min()>=.05
def authority():
 q=json.loads((R/'parent.json').read_text())
 assert q['adv21']==1000000 and q['certified']==0
 assert not q['allow_02'] and not q['allow_03']
 return q
if __name__=='__main__':
 green();q=authority()
 import sys
 print(q['certified'],'of',q['required'],'certifications')
 if '--require-02' in sys.argv or '--require-03' in sys.argv:sys.exit(2)
