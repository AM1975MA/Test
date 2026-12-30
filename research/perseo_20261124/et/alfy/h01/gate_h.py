"""Fail-closed delivery and status check."""
import hashlib,json,sys
from pathlib import Path
R=Path('results')
def state():
    import csv
    def rows(name):
        with open(R/(name+'.csv')) as f:return list(csv.DictReader(f))
    prior=json.loads((R/'G2_gate.json').read_text())
    pre=json.loads((R/'preflight.json').read_text())
    if not pre['pass'] or prior['allow_02'] or prior['allow_03']:raise ValueError('input')
    if '16 passed' not in (R/'tests.txt').read_text():raise ValueError('checks')
    cases=rows('primary')
    if len(cases)!=36 or len(rows('sizes'))!=144:raise ValueError('coverage')
    dig={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for p in (Path('.'),R) for f in sorted(p.iterdir())
         if f.is_file() and f.name not in ['gate01H.json','SHA256.txt'] and f.suffix in ['.md','.py','.csv','.html','.txt','.json']}
    return dict(stage='ALFY-01H',run='ALFY-02C EXPERIMENTAL H1',prior='ALFY-01G G2',reference=1000000,alternative=500000,
          order_sizes=[250,500,1000,2000,5000,10000],controls=prior['controls'],data_pass=0,needed=12,
          allow_02=False,allow_03=False,independent=False,checks=16,significant=sum(float(x['p_holm'])<.05 for x in cases),
          sha256=dig)
if __name__=='__main__':
    if sys.argv[1:] not in [['--verify'],['--require-02']]:raise SystemExit(1)
    if state()!=json.loads((R/'gate01H.json').read_text()):raise RuntimeError('integrity')
    print('H1 verified. ALFY-02 STOP. ALFY-03 STOP.')
    if sys.argv[1]=='--require-02':raise SystemExit(2)
