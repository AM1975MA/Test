"""Fail closed unless dated data, instrument identity and action controls all pass."""
from pathlib import Path
import json,re,hashlib,sys
R=Path('results')
P=Path('private')
def read(k):return json.loads((R/(k+'.json')).read_text())
def inputs():
    return [*sorted(R.glob('*.json')),*sorted(R.glob('*.csv')),R/'tests.txt',
        *sorted(P.glob('*.parquet')),*sorted(P.glob('*.csv')),*sorted(Path('.').glob('*.py')),*sorted(Path('.').glob('*.csv'))]
def fingerprint():
    a={}
    for f in inputs():
        if f.name=='gate01D.json':continue
        with f.open('rb') as h:a[str(f)]=hashlib.file_digest(h,'sha256').hexdigest()
    return a
def release(checks):
    return set(checks)=={'TR','USA','EU'} and all(
        set(d)=={'versions','exits','cash','splits'} and all(v=='PASS' for v in d.values()) for d in checks.values())
def run():
    t=read('temporal')
    e=read('exits')
    a=read('cash')
    s=read('splits')
    q=read('europe')
    views=read('views')
    if read('evidence')['prior_snapshot']!=9 or any(views[m]['rows']!=n for m,n in [('USA',4652216),('XETRA',3204562)]):
        raise ValueError('input or output mismatch')
    checks={}
    problems={}
    for m in ['TR','USA','EU']:
        c={}
        v=t['metadata'][m]
        c['versions']='MISSING' if v['missing'] or not v['certified'] else 'REVIEW'
        if m=='USA':
            c['exits']='GAPS' if e[m]['pending_899'] or e[m]['ambiguous_dates'] else 'REVIEW'
            c['cash']='UNRESOLVED' if a['prior_conflict']!=a['reviewed'] or a['quarantine'] else ('RETROSPECTIVE' if a['certified_for_decision']<a['available_research'] else 'REVIEW')
            c['splits']='BASIS_UNVERIFIED' if s['uncertain'] or s['all'].get('price_only',0) else 'REVIEW'
            problems[m]=['Filtri retrospettivi su ticker e leva','Gli eventi riconciliati non attestano la disponibilità in t','Identità e prezzi terminali incompleti']
        else:
            c['exits']='MEMBERSHIP_UNVERIFIED' if m=='TR' else ('GAPS' if e['XETRA']['unknown_price'] else 'REVIEW')
            c['cash']='GAPS' if q[m]['unknown'] or q[m]['discrepancy'] else 'REVIEW'
            c['splits']='PARTIAL' if q[m]['unmarked'] or q[m]['unknown'] else 'REVIEW'
            problems[m]=['Controllo eventi incompleto','Mancano le revisioni storiche','Paniere retrospettivo senza uscite storiche verificate' if m=='TR' else 'Ultime quotazioni mancanti']
        checks[m]=c
    test=re.search(r'(\d+) passed', (R/'tests.txt').read_text())
    if not test or 'failed' in (R/'tests.txt').read_text():raise ValueError('test')
    ok=release(checks)
    return dict(stage='ALFY-01D',date_range=['2020-01-02','2026-11-02'],adv_min=1000000,TR_EU='EUR',USA='USD',test_count=int(test[1]),
        checks=checks,blockers=problems,passed=ok,ALFY_02='AUTHORIZED' if ok else 'BLOCKED',fingerprints=fingerprint())
def require02():
    actual=run()
    if read('gate01D')!=actual or not actual['passed']:raise RuntimeError('ALFY-02 sospeso')
if __name__=='__main__':
    if sys.argv[1:]==['--require-02']:
        try:require02()
        except RuntimeError as err:print(err);sys.exit(2)
    elif not sys.argv[1:]:
        data=run()
        (R/'gate01D.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
        print(data['ALFY_02'])
    else:raise SystemExit(1)
