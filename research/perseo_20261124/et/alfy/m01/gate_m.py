"""Fail closed. Neither source availability nor subsequent diagnostics override the noise stop."""
from pathlib import Path
import json,sys,hashlib
R=Path('results')
def state():
 x=json.loads((R/'confirmation.json').read_text())
 assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in x['sha'].items())
 assert not x['first_gate'] and not x['confirmed_checks']
 parent=json.loads((R/'parent.json').read_text())
 assert parent['certified']==0 and not parent['allow_02'] and not parent['allow_03']
 return dict(stage='ALFY-01M',adv21=parent['adv21'],status='STOP_NOISE',first_gate=False,replication=False,allow_market_test=False,allow_02=False,allow_03=False,certified=0,required=12,price_test=None,spread_test=None,rotation_test=None,incremental_ic=None,reason='noise alerts at H=5 IC and H=21 Sharpe',data_only=['SEC archive inventory','as-of mapping on identity keys','EDGAR source audit'])
if __name__=='__main__':
 x=state();print(x['status'])
 if '--record' in sys.argv:(R/'gate01M.json').write_text(json.dumps(x,indent=2)+'\n')
 if any(s in sys.argv for s in ['--market','--require-02','--require-03']):sys.exit(2)
