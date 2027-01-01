"""Generate decision calendar without reading any future returns. Work inside the TC10 archive."""
from pathlib import Path
import numpy as np, pandas as pd, os, sys
R=Path(__file__).resolve().parent
os.chdir(R/'tc')
sys.path.insert(0,str(R/'tc'/'tc09'))
Path('tc/results').mkdir(parents=True,exist_ok=True)
import conto as tc
from criteri import S
D=R/'private';O=R/'out'
for p in (D,O):p.mkdir(exist_ok=True)
def save(x,f):
    pd.DataFrame(x).to_csv(O/(f+'.csv'),index=False,float_format='%.12g')
def signals():
    a=R/'kr'/'private'
    x=pd.read_parquet(a/'index.parquet',columns=['area','data','adv','j'])
    raw=np.load(a/'kronos.npy').astype(float)
    rr=np.load(a/'features.npz')['r'][:,-21:].astype(float)
    assert raw.shape==(len(x),8,22) and x.index.equals(pd.RangeIndex(len(x)))
    assert np.isfinite(raw).all() and (raw>0).all() and x.adv.min()>=1e6
    k=raw[:,:,21]/raw[:,:,0]-1
    x=x.assign(K=k.mean(1),KA=k[:,:4].mean(1),KB=k[:,4:].mean(1),REV=1-(1+rr).prod(1))
    agg=x.groupby(['area','data']).agg(K=('K','mean'),KA=('KA','mean'),KB=('KB','mean'),REV=('REV','mean'),n=('j','size')).reset_index()
    assert agg.n.between(10,20).all()
    np.testing.assert_allclose(agg.K,(agg.KA+agg.KB)*.5)
    return agg
def calendar(m,d,s,lead=0):
    # The next month's target is set on its preceding close h. Only information through h-lead is allowed.
    u=s[s.area==m].copy()
    u['h']=d.get_indexer(u.data)
    assert (u.h>=0).all() and u.h.is_monotonic_increasing
    eligible=u[u['data']<'2026-10-01']
    assert (eligible.h+22<len(d)).all()
    assert len(u)-len(eligible)==4
    starts=np.flatnonzero(~d.to_period('M').duplicated())
    starts=starts[d[starts]>='2024-07-01']
    assert len(starts)==29 and starts[-1]==len(d)-1
    rows=[]
    for a,b in zip(starts[:-1],starts[1:]):
        h=a-1
        z=eligible[eligible.h<=h-lead].iloc[-1]
        age=h-lead-z.h
        valid=0<=age<=5
        row=dict(area=m,mese=d[a].strftime('%Y-%m'),prima=d[a].date(),fine=d[b].date(),
                 chiusura=d[h].date(),anticipo=lead,segnale=z.data.date() if valid else None,
                 eta=int(h-z.h) if valid else None,n=int(z.n) if valid else 0,h=h,stop=b-1)
        for k in ['K','KA','KB','REV']:row[k]=float(z[k]) if valid else np.nan
        rows.append(row)
    return pd.DataFrame(rows),eligible
def base():
    s=signals()
    s.to_csv(D/'origini.csv',index=False)
    audit=[];rows=[]
    for m in tc.AREAS:
        e,d,ix,names,j,w,q,run=tc.markets(m)
        c,u=calendar(m,d,s)
        rows.append(c)
        with np.load(f'p09/{m}_conti.npz') as z:
            fx=tc.rates(m,d[ix:]);np.testing.assert_array_equal(fx,z['fx2024'])
            cap=round(10000*fx[0],2)
            for sc in S:
                for rule in ['Z','I150']:
                    y,o,*_=run(j,sc,rule,ix,cap)
                    t=f'2024_{sc}_{rule}'
                    np.testing.assert_allclose(y,z[t],rtol=0,atol=1.e-6)
                    np.testing.assert_array_equal(o,z[t+'_ordini'])
                    err,mc,_=tc.audit(e,o,ix,y,sc,cap)
                    audit.append(dict(area=m,scenario=sc,base=rule,ordini=len(o),scarto_nav=abs(y-z[t]).max(),scarto_contabile=err,min_cassa=mc,ultimo=d[-1].date(),saldo_eur=y[-1]/fx[-1],finestre=len(c),valide=c.K.count(),origini=len(u)))
    assert len(audit)==24
    save(audit,'controlli')
    pd.concat(rows).to_csv(D/'calendario.csv',index=False)
    print(pd.DataFrame(audit).query("scenario=='c1'").to_string(index=False))
    print(pd.concat(rows).query('n==0')[['area','mese']])
if __name__=='__main__':base()
