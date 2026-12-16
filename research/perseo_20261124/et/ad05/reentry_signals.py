"""AD05B. Lock the AD04C entry. Examine the first possible exit only."""
from shared import *
RE=['Rientro','Pari','Cinque']
def propose(rows):
    states={name:True for name in RE}
    out=[]
    for a in rows.sort_values('t').itertuples():
        if a.age>=5:
            if a.balance>=0:states['Pari']=False
            if a.balance>=0 or a.Percorso_back>.0005:states['Rientro']=False
            if a.age>=9:states['Cinque']=False
        out.append(dict(market=a.market,month=a.month,date=a.date,t=a.t,age=a.age,**states))
    return out
if __name__=='__main__':
    f=get('early_forecasts',True)
    p=readall('forecasts')
    rows=[]
    for a in f[f.Live].itertuples():
        g=p[(p.market==a.market)&(p.month==a.month)]
        assert g.iloc[0].date==a.observed and g.iloc[1].date==a.act
        rows.extend(propose(g))
    assert len(f[f.Live])==41
    save(rows,'reentry_decisions')
