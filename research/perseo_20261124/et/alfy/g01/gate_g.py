"""Verify the frozen experimental release. Never authorize a portfolio or the official model stage."""
from pathlib import Path
import csv,hashlib,json,argparse
R=Path('results')
def req(ok,issue):
    if not ok:raise RuntimeError(issue)
def read(n):
    return json.loads((R/(n+'.json')).read_text())
def rows(n):
    with open(R/(n+'.csv')) as f:return list(csv.DictReader(f))
def state():
    prior=read('F2_gate01F')
    req(prior['allow_02'] is False and prior['needed']==12 and prior['explicit_PASS']==0,'prior')
    noise=read('noise_gate')
    req(noise['pass'] and noise['tests']==140 and noise['replicas']==100 and noise['holm_min']>.05,'noise')
    req('23 passed' in (R/'preflight.txt').read_text() and '24 passed' in (R/'tests.txt').read_text(),'tests')
    sig=rows('signal')
    req(len(sig)==420 and all(i['official']=='False' for i in sig),'signal')
    rep=rows('replication')
    req(len(rep)==21 and all(i['equivalent']=='True' for i in rep),'F2')
    mat=rows('comparison')
    req(len(mat)==60 and len(set(tuple(r[s] for s in ['market','view','adv','H']) for r in mat))==60,'coverage')
    models=[i for i in sig if i['score']!='mom63']
    alt=[i for i in rows('paired') if i['adv']!='1000000']
    req(len(alt)==48 and len(models)==360,'dimensions')
    digest={}
    for folder in (Path('.'),R):
        for f in sorted(folder.iterdir()):
            if f.is_file() and f.name not in ['gate01G.json','SHA256.txt','seeds.csv'] and f.suffix in ['.py','.md','.json','.csv','.txt']:
                digest[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest()
    return dict(stage='ALFY-01G',run='ALFY-02B EXPERIMENTAL G2',baseline=1000000,
                thresholds=[100000,250000,500000,1000000,5000000],currency=prior['currency'],controls=prior['controls'],
                noise_tests=140,noise_pass=True,initial_checks=23,release_checks=24,independent=False,
                quarantined=['FRAK','FFR','WBND','BTF'],alternative_comparisons=len(alt),
                holm_changes=sum(float(a['p_holm'])<.05 for a in alt),
                holm_improvements=sum(float(a['p_holm'])<.05 and float(a['delta'])>0 for a in alt),
                nominal=sum(a['nominal']=='True' for a in models),
                joint_significant=sum(a['nominal']=='True' and float(a['p_holm'])<.05 and float(a['p_delta_holm'])<.05 for a in models),
                allow_02=False,allow_03=False,sha256=digest)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    arg=parser.add_mutually_exclusive_group(required=True)
    arg.add_argument('--verify',action='store_true')
    arg.add_argument('--require-02',action='store_true')
    a=parser.parse_args()
    req(state()==read('gate01G'),'fingerprint or content')
    print('ALFY-01G G2 verified. Official ALFY-02 STOP. ALFY-03 STOP.')
    if a.require_02:raise SystemExit(2)
