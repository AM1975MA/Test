"""Fail closed on incomplete 01B evidence. This audit cannot issue a production certificate."""
from pathlib import Path
import json, sys, re
import pandas as pd
import pyarrow.parquet as pq
from src.gates import require
from src.data import C
R=Path('results')
P=Path('private')
MARKETS=('TR','USA','EU')

def read(name):
    return json.loads((R/(name+'.json')).read_text())

def evaluate():
    require()
    if C['adv_min']!=1_000_000 or C['clone_corr']!=.98 or C['horizons']!=[5,21]:
        raise ValueError('Setup cambiato')
    if not re.search(r'^21 passed', (R/'tests.txt').read_text(),flags=re.M):
        raise ValueError('Test non verificati')
    q=pd.read_csv(R/'quality.csv').set_index('universe',verify_integrity=True)
    records=pd.read_csv(R/'reconciliation.csv').set_index('universe',verify_integrity=True)
    a=read('independent')
    link=read('links')
    fields={n:set(pq.read_schema(P/(n+'.parquet')).names) for n in ('chart_prices','us_sources')}
    out=[]
    for m in MARKETS:
        s=q.loc[m]
        k=records.loc[m]
        daily=pd.read_csv(R/(m+'_daily.csv'))
        if len(daily)!=k.calendar_days or daily.after_clones.median()!=s.med_after_clones:
            raise ValueError('Risultati discordanti '+m)
        tables=['chart_prices']+(['us_sources'] if m=='USA' else [])
        missing=lambda col:any(col not in fields[t] for t in tables)
        p1=[];p2=[];p3=[];p4=[]
        if missing('known_at'):p1.append('publication_timestamp_missing')
        if missing('revision_id'):p1.append('historical_bar_versions_unverified')
        if missing('nominal_basis_verified'):p2.append('split_and_original_quote_basis_unverified')
        if s.bars_event_feed<s.bars:p2.append('missing_event_history')
        if s.diff75:p2.append('unresolved_adjusted_return_disagreement')
        if missing('is_member') or missing('is_leveraged_or_inverse'):p3.append('historical_membership_and_leverage_unverified')
        if missing('status'):p3.append('last_tradable_quote_and_delistings_unverified')
        if m=='TR':
            if a[m]['pre_launch_sessions']:p3.append('pre_launch_sessions')
            if missing('broker_available_at'):p3.append('historical_broker_availability_missing')
        if m=='EU' and a[m]['explicit']>link['xeta_dated_terminations_with_price']:
            p3.append('missing_terminated_listings')
        if m=='USA' and a[m]['multiple_ids']+a[m]['missing_id']:
            p3.append('ambiguous_or_missing_series_id')
        if (daily.after_clones==0).any():p4.append('sessions_without_candidates')
        if p1 or p2 or p3:p4.append('inventory_not_certifiable')
        stages=[p1,p2,p3,p4]
        if all(not item for item in stages):
            raise RuntimeError('Nuovo schema o nuove prove. Rieseguire la verifica storica completa prima del rilascio.')
        out.append(dict(market=m,currency=C['currency'][m],inventory=int(s.inventory),
                 certified_rows=0,passed=False,
                 checks=[dict(point=i,issues=issues,result='STOP' if issues else 'REVIEW')
                         for i,issues in enumerate(stages,1)]))
    return dict(gate='ALFY-01B',adv21_min=C['adv_min'],date_range=['2020-01-02','2026-11-02'],
                verified_00=True,passed_tests=21,markets=out,pass_gate=all(x['passed'] for x in out),
                ALFY_02='BLOCKED')

def require02():
    actual=evaluate()
    if actual!=read('gate01B') or not actual['pass_gate'] or actual['ALFY_02']!='AUTHORIZED':
        raise RuntimeError('ALFY-02 bloccato. Vedi results/gate01B.json')

if __name__=='__main__':
    if sys.argv[1:]==['--require-02']:
        try:require02()
        except RuntimeError as err:
            print(err,file=sys.stderr)
            sys.exit(2)
    elif not sys.argv[1:]:
        data=evaluate()
        (R/'gate01B.json').write_text(json.dumps(data,indent=2)+'\n')
        print(data['ALFY_02'])
    else:raise SystemExit('Uso python gate.py [--require-02]')
