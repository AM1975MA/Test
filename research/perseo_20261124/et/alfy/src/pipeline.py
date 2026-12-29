from .data import prepare
from .costs import costs
from .features import features,transforms
from .universe import screening,winners
from .targets import pca_basis,labels
import numpy as np

def panel(p):
    clean=prepare(p)
    x=features(clean)
    adv,ok=screening(clean,x)
    return clean,x,adv,ok,costs(clean)

def section(panel,t):
    p,x,adv,ok,cost=panel
    ix,all_ix,cluster=winners(p['ret'][t-62:t+1],adv[t],ok[t],p['ids'])
    if len(ix)<4 or t<252:
        raise ValueError('insufficient history or breadth')
    raw=np.column_stack([a[t,ix] for a in x.values()])
    X=transforms(raw,p['groups'][t,ix])
    B=pca_basis(p['ret'][t-251:t+1,ix])
    return dict(ix=ix,pre=all_ix,cluster=cluster,raw=raw,X=X,B=B,
                sigma=x['sd21'][t,ix],momentum=x['mom63'][t,ix])

def outcomes(panel,t,h,s):
    return labels(panel[0],t,h,s['ix'],s['sigma'],s['B'])
