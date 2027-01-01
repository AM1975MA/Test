import os,sys,time,multiprocessing as mp
sys.path.insert(0,'../op2')
from base import *
from predict import read,basis,train,L
from mix import reg
D=Path('../p3');T=Path('../op3/out')
def save3(x,name):
    pd.DataFrame(x).to_csv(T/(name+'.csv'),index=False,float_format='%.12g')
def age(y):
    i=np.arange(len(y))
    return i-np.maximum.accumulate(np.where(y>=np.maximum.accumulate(y),i,0))
def stall(y,ix):
    u=age(y)
    q=np.cumsum(u)[ix-1];n=np.cumsum(u>0)[ix-1]
    ref=np.divide(q,n,out=np.full(len(n),np.nan),where=n>0)
    return u[ix],ref,(u[ix]>ref)
def zplans(m,g):
    with np.load(f'data/sim13r/{m}_piani.npz') as z:return tuple(z[g+'_Z_'+k] for k in ('ids','w','q'))
def dates(m):
    with np.load(f'data/sim8/{m}_mercato.npz') as e:return pd.DatetimeIndex(e['days']),e['mo'][24:]
def typ(x):
    return '2022-24' if x<'2025' else '2025-26'
def poolrun(f,keys,w=5):
    with mp.get_context('fork').Pool(int(os.getenv('OP3_WORKERS',w))) as p:return list(p.imap(f,keys))
