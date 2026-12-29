"""Evaluate the frozen audit. No automatic promotion of a research observation."""
import hashlib, json, re, sys
from pathlib import Path
P=Path('private')
R=Path('results')
M=('TR','USA','EU')
CHECK=('versions','exits','cash','splits')
DEST=R/'gate01E.json'

def read(stem):
    return json.loads((R/(stem+'.json')).read_text())

def passed(checks):
    return set(checks)==set(M) and all(set(checks[m])==set(CHECK) and
        all(checks[m][k]=='PASS' for k in CHECK) for m in M)

def fingerprint():
    files=[f for root in [Path('.'),P,R] for f in root.iterdir() if f.is_file() and f!=DEST and
           f.suffix in {'.py','.parquet','.json','.csv','.txt','.md'} and f.name not in {'SHA256.txt','README.md'}]
    return {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)}

def evaluate():
    cov=read('coverage')
    checks={k:v.copy() for k,v in cov['inherited'].items()}
    us,eu,sp,rv=map(read,['us','eu','units','revisions'])
    if rv['paired']<rv['expected'] or not rv['certified'] or read('june')['switched']:
        checks['USA']['versions']='UNVERIFIED_AT_DECISION'
    if us['new_count']!=899 or us['certified']<us['scope']:checks['USA']['exits']='INCOMPLETE'
    if sp['pending'] or sp['model']!=sp['total']:checks['USA']['splits']='UNVERIFIED_BASIS'
    if eu['missing_date'] or eu['prices_confirmed']!=eu['records']:checks['EU']['exits']='INCOMPLETE'
    for m in M:
        if cov['panels'][m]['unknown_or_conflict']>0:checks[m]['cash']='GAPS' if m!='USA' else 'RETROSPECTIVE'
    audit=all(not any(p[k] for k in ['exposed','risk_remains','below_or_invalid','approved','unclassified']) for p in cov['panels'].values())
    tests=(R/'tests.txt').read_text()
    n=re.search(r'(\d+) passed',tests)
    verified=bool(n and int(n[1])>=20 and not re.search(r'failed|error|skipped',tests,re.I))
    return dict(stage='ALFY-01E',start='2020-01-02',end='2026-11-02',adv_min=1000000,
        currency={'TR':'EUR','USA':'USD','EU':'EUR'},test_count=int(n[1]) if n else 0,
        technical_checks=bool(audit and verified),checks=checks,
        allow_02=bool(audit and verified and passed(checks)),sha256=fingerprint())

if __name__=='__main__':
    result=evaluate()
    if '--require-02' in sys.argv or '--verify' in sys.argv:
        if result!=read('gate01E'):sys.exit('Snapshot changed')
    else:
        if not result['technical_checks']:sys.exit('Technical checks incomplete')
        DEST.write_text(json.dumps(result,indent=2)+'\n')
    print('Technical tests',result['test_count'],'| ALFY-02', 'PASS' if result['allow_02'] else 'STOP')
    if '--require-02' in sys.argv and not result['allow_02']:sys.exit(2)
