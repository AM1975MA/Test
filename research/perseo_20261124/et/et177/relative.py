"""Controllo descrittivo congelato dopo i conteggi di J."""
from common import *
def relative(t):
    x=t.copy()
    x['threshold_a']=x.f1+x.f3;x['threshold_b']=x.f2+x.f3
    a=x.available&x.weak_a&(x.pred_a< -x.cost_a)&(x.prob_a>x.threshold_a)
    b=x.available&x.weak_b&(x.pred_b< -x.cost_b)&(x.prob_b>x.threshold_b)
    r=a.astype(int)+2*b.astype(int)
    x['signal_R']=r
    x['R']=r.where(r.ne(0).groupby([x.m,x.plan]).cumsum()==1,0)
    return x
if __name__=='__main__':
    data=relative(read('predictions'))
    assert data[data.R!=0].groupby(['m','plan']).size().le(1).all()
    save(data[K+['threshold_a','threshold_b','signal_R','R']],'extension.csv')
    print(data[data.R!=0].groupby('m').size())
