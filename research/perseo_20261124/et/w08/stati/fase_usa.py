"""Per le etichette ausiliarie U75, U44 USA usa il veto solo nella fase POST_LUGLIO."""
from pathlib import Path
src2=Path('coda.py').read_text()
exec(src2[:src2.index('for name in sys.argv[1:]')])
name='USA'
m=extend(name)
ctx=m.ctx
q,dates,signal,corr,benchmark=ctx
fit=Predictor(m.items,m.truth)
cut=dates.get_loc(BEGIN)
for case in CASES[:2]:
    obs=LiveVeto(m.inputs,lambda e,d:fit.choose(e,d,RICH)[0],lambda k:cut<=k<len(dates)-1)
    ctl=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,benchmark),0)
    def execute(state,events,**kw):
        return engine(dict(state,_decision_observer=obs),events,**kw)
    _,book,_,stops,orders=replay.simulate(previous,execute,q,signal,corr,name,case,ctl)
    replay.check_orders(q,book,orders,stops)
    nav=book['ledger'][cut:,0]
    p=pd.DataFrame(dict(date=dates[cut:],nav=nav/nav[0]))
    with ZipFile(next(Path('archives').rglob('PERSEO_U44*.zip'))) as z:
        old=pd.read_csv(z.open('u44_veto/results/NAV.csv'),parse_dates=['date'],float_precision='round_trip')
    ref=old[(old.phase=='POST_LUGLIO')&(old.model=='RICCO')&(old.cost==case[0])]
    np.testing.assert_array_equal(p.date,ref.date)
    err=max(abs(p.nav.values-ref.nav.values))
    print(case,err)
    assert err<1.e-10
    p.to_csv('tail/fase_USA'+str(case[0])+'.csv',index=False)
