"""C01 selection, using the HF06 price replay with the HF08 frozen rules."""
from scelta import *
import tempfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Q/'prova'))
import rettifiche as d2

def native():
    s=pd.read_pickle('tmp/actions.pkl')
    engine.ARMS=ARMS
    data=engine.paths(s)
    pd.to_pickle(data,'tmp/data.pkl')
    return data

def corrected(m):
    s=pd.read_pickle('tmp/actions.pkl').query('market==@m')
    ref=pd.read_csv(Q/'prova/out/e_metriche.csv',float_precision='round_trip').query("market==@m and arm in ['UNICA','F7']")
    before=c.src.R
    tables=[]
    with tempfile.TemporaryDirectory(dir='tmp') as td:
        folder=Path(td).resolve()
        for f in ('inputs','plans','macro.csv','project'):(folder/f).symlink_to(before/f)
        (folder/'corrette').mkdir()
        np.savez(folder/'corrette'/f'{m}.npz',**d2.carica(m))
        try:
            c.src.R=folder
            ctrl=c.controls(m)
            for arm in ['UNICA','F7']+ARMS:
                scores=s[engine.FIELDS].copy()
                x=s[arm] if arm in ARMS else s['Insieme']
                scores['r01_gross']=scores['e01_gross']=x
                scores['r01']=scores['e01']=x-s.cost
                h=c.History(ctrl,scores,trail=False)
                for sc in c.CASES:
                    r=c.run_native(*ctrl[0][arm],sc) if arm in c.CONTROL else c.replay('R01',sc,scores,history=h)
                    ledger=c.ledger(m,arm,sc,r,h)
                    tables.append(ledger)
            out={k:pd.concat([x[k] for x in tables if k in x],ignore_index=True) for k in ['metriche','riconciliazione','decisioni','mesi','eseguiti']}
            match=out['metriche'].merge(ref,on=['market','arm','scenario','period'],validate='1:1')
            assert len(match)==24
            for field in ['cagr','maxdd','final','orders','fees']:
                assert abs(match[field+'_x']-match[field+'_y']).max()<1.e-7
        finally:c.src.R=before
    audit=c.check_sessions(out.pop('eseguiti'))
    assert not (audit.date_unknown|audit.off_session).any()
    out['decisioni']=out['decisioni'][engine.KEY+['date','proposal','action','cost','net','reason','buy_on_day','orders_on_day']]
    print('D2',m,'done',flush=True)
    return out

def run_d2():
    with ProcessPoolExecutor(3) as pool:
        x=list(pool.map(corrected,M))
    for k in x[0]:
        save('D2_'+k,pd.concat([t[k] for t in x],ignore_index=True),k in ['mesi','decisioni'])
if __name__=='__main__':
    native()
    run_d2()
