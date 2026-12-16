"""Intervene on unmatured values and on future sections, including dates for the shared baseline."""
from train import *
def main():
    db,_=panel()
    forecasts=unpack('pred')
    a=unpack('actions')
    fits=read('fit')
    assert (fits.last_shared<fits.cut).all() and (fits['last']<fits.cut).all()
    assert (a.latest_sel.isna()|(a.latest_sel<a.cut)).all()
    rows=[]
    for cut in ['2023-04-01','2025-07-01']:
        alt={}
        for key,t in db.items():
            copy=NS(**vars(t))
            if pd.isna(t.end) or t.end>=cut:
                copy.y=np.linspace(-.9,1.3,len(t.y));copy.V=np.ones(len(t.y),bool);copy.fit=pd.notna(t.end)
            if quarter(t.dt)>cut:copy.x=t.x*4+100
            alt[key]=copy
        new=train(alt,cut,[])
        for key,p in new.items():
            t=db[key];g=forecasts[(forecasts.market==t.m)&(forecasts.date==t.dt)].sort_values('position')
            assert list(g.ticker)==list(t.ix)
            dif=max(np.max(abs(g[n].to_numpy()-v)) for n,v in p.items())
            assert dif<=1.e-12
            rows.append(dict(cut=cut,market=t.m,date=t.dt,n=len(g),max_change=dif))
    save(rows,'prefix')
    print(len(rows),'prefix tests OK')
if __name__=='__main__':main()
