"""ET134. Fixed ten members, two position objective. Only matured labels enter fitting."""
import sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
sys.path.insert(0,'et132')
from base import data132,history,rd,save,digest,ID,M,key,order,scores
K=Path('et134/lock');O=Path('et134/out')
cols=['et90','orig','lv','A','E']
d=np.array([1.,1/np.log2(3)]+[0.]*8)
off=-.25*np.log(np.arange(1,11))
def initial():
    a=data132()
    for path in ['et132/lock/orders.csv.gz','et132/b/orders.csv.gz']:
        f=rd(path)
        assert np.array_equal(a.row,f.row)
        a=a.merge(f,on='row',validate='1:1')
    assert len(a)==58030 and a.row.is_unique
    return a
def design(h):
    x=np.column_stack([-np.log(h.ET90),-np.log(h.ORIG),h.lv,h.A,h.E])
    sd=x.std(0)
    x=np.clip((x-x.mean(0))/np.where(np.ptp(x,axis=0)>0,sd,1.),-3,3)
    x[:,np.ptp(x,axis=0)==0]=0
    assert np.isfinite(x).all()
    return x
def term(x,y,end):
    delta=y[:,None]-y[None,:]
    w=delta*abs(d[:,None]-d[None,:])
    i,j=np.where(w>0)
    if not len(i):return
    return x[i]-x[j],off[i]-off[j],w[i,j]/w[i,j].sum(),end
def fit(terms):
    if len(terms)<6:return np.zeros(5)
    X,o,w=[np.concatenate(v) for v in list(zip(*terms))[:3]]
    w=w/len(terms)
    assert np.isclose(w.sum(),1)
    def loss(b):
        z=X@b+o
        return w@np.logaddexp(0,-z)+.5*(b@b),b-X.T@(w*expit(-z))
    res=minimize(loss,np.zeros(5),jac=True,method='BFGS',options={'gtol':1.e-11})
    assert np.max(abs(res.jac))<1.e-7
    return res.x
def run():
    a=initial();ys=history()
    assert a[ID].reset_index(drop=True).equals(ys.iloc[a.row][ID].reset_index(drop=True))
    out=[];log=[];fits=[];training=[]
    for m in M:
        pending=[];past={'H':[],'U':[]}
        for q,p in a[a.market==m].groupby('cut'):
            other=[]
            for date,rows,x in pending:
                y=ys.iloc[rows]
                if not (y.complete.all() and y.end.nunique()==1 and y.end.iat[0]<q):
                    other.append((date,rows,x));continue
                end=y.end.iat[0];assert date<end<q
                rec=dict(market=m,date=date,end=end,cut=q,valid=y.valid.sum(),H=False,U=False)
                if y.valid.all():
                    up=y.up.to_numpy(int);dn=y.dn.to_numpy(int)
                    for name,v in [('H',up-dn),('U',up)]:
                        obj=term(x,v,end)
                        if obj is not None:
                            past[name].append(obj);rec[name]=True
                training.append(rec)
            pending=other
            coef={}
            for name,terms in past.items():
                b=coef[name]=fit(terms)
                last=max((t[-1] for t in terms),default='')
                assert last<q
                fits.append(dict(market=m,cut=q,model=name,months=len(terms),last=last,**dict(zip(cols,b))))
            for t,g in p.groupby('date'):
                for name,v in scores(g).items():assert np.array_equal(order(v,g),g[name])
                rr=g.ET90.to_numpy().copy();ix=np.flatnonzero(rr<=20)
                rr[ix[np.lexsort((rr[ix],rr[ix]*g.ORIG.to_numpy()[ix]))]]=np.arange(1,21)
                assert np.array_equal(rr,g.R)
                ix=np.argsort(rr)[:10];h=g.iloc[ix];x=design(h)
                pending.append((t,h.row.to_numpy(),x))
                result=dict(row=g.row.to_numpy())
                for name,b in coef.items():
                    r=rr.copy()
                    r[ix[np.argsort(-(off+x@b),kind='stable')]]=np.arange(1,11)
                    assert np.array_equal(np.sort(r),np.arange(1,len(g)+1))
                    assert np.array_equal(r<=10,rr<=10) and np.array_equal(r[rr>10],rr[rr>10])
                    result[name]=r
                out.append(pd.DataFrame(result))
                log.append(dict(market=m,date=t,cut=q,n=len(g),features=digest(x.round(11)),orders=digest(np.array(list(result.values()),dtype='<i4'))))
    v=pd.concat(out).sort_values('row')
    assert len(fits)==120 and len(log)==174 and np.array_equal(a.row,v.row)
    save(fits,K/'fit.csv');save(training,K/'training.csv');save(log,K/'clock.csv')
    (K/'orders.csv.gz').write_bytes(gzip.compress(v.to_csv(index=False).encode(),mtime=0))
    print(len(v),len(log),len(fits))
if __name__=='__main__':run()
