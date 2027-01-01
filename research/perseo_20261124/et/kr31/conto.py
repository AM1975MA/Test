from pathlib import Path
import numpy as np,pandas as pd,sys,time,os,multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from tc.x3.motore import prepara
from private import audit
AREAS=['TR','USA','EU']
G=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
S={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'v1':(1,.01,15,10),'v2':(2,.01,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
audit.S=S
D=Path('private');O=Path('out')
def save(data,name,priv=False):
    df=pd.DataFrame(data);df.to_csv((D if priv else O)/(name+'.csv'),index=False,float_format='%.12g');return df
def read(path):
    with np.load(path) as a:return dict(a)
ME=pd.date_range('2020-01-01',periods=82,freq='MS').strftime('%Y-%m')
isH=ME.isin(pd.read_csv(D/'mesi_forti.csv').query("area=='TR' and regola=='H'").mese)
period=np.arange(82);tri=(period>=24)&(period<60);recent=period>=60
ord22=(period>=24)&(period<48)&~isH
assert sum(ord22)==22 and sum(isH)==13
def environment(m):
    global E,sim,W,B,dates,mo,area,pad
    E=read(f'tc/data/sim8/{m}_mercato.npz')
    dates=pd.DatetimeIndex(E['days']);mo=E['mo'];area=m
    assert (dates[mo[:-1]].strftime('%Y-%m')==ME).all() and mo[-1]==len(dates)-1
    sim=prepara(E,tuple(E[k] for k in ('op','lo','pc','ok','conf','med'))+(E['div'] if m=='TR' else None,),E['vol'])
    pad=np.broadcast_to(0.,E['op'].shape)
    W=read(f'tc/data/sim13r/{m}_piani.npz');B=read(f'tc/data/orig/run/{m}_piani.npz')
def plan(g):
    ids,w,q=(W[g+'_Z_'+k] for k in ('ids','w','q'))
    mode,br,cp,shock=(B[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(D/f'distanze/{g}_I.npz') as z:base=z[area]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    def run(sc,x=None):
        lag,frac,bp,slip=S[sc]
        y,o,*_=sim(area,ids,w,mode,dist,cp,0,len(dates)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=frac,shock=shock,
            variante='E',vincolo='J',quote=q if x is None else q*x[:,None],bm=int(E['bm']),margine_asta=pad)
        return y,o
    return run
def perf(r):return 100*np.expm1(r.sum())
def age(y,eps=0):
    d=y/np.maximum.accumulate(y)-1
    j=np.arange(len(y))
    return j-np.maximum.accumulate(np.where(d>=-eps,j,0))
def monthly(y,mo):return np.log(y[mo[1:]]/y[mo[:-1]])
def stats(y,mo,o):
    r=monthly(y,mo);s=slice(mo[24]+1,mo[60]+1)
    return dict(finale=y[-1],calo=100*np.min(y/np.maximum.accumulate(y)-1),stallo=(age(y)[s]>=63).sum(),
        toll=(age(y,.001)[s]>=63).sum(),durata=age(y)[s].max(),triennio=perf(r[tri]),ord22=perf(r[ord22]),forti=perf(r[isH]),
        altri69=perf(r[~isH]),recente=perf(r[recent]),ordini=len(o),spese=o['fee'].sum())
def check(g):
    run=plan(g);rows=[];nav={}
    if g=='FULL':ref=read('g9priv/'+area+'_conto.npz')
    for sc in S:
        y,o=run(sc)
        if g=='FULL':
            np.testing.assert_allclose(y,ref[sc+'Z'],atol=1.e-6,rtol=0.)
            np.testing.assert_allclose(o['price'],ref[sc+'Zo']['price'],atol=1.e-8,rtol=0.)
            for k in ['day','id','qty','stop']:np.testing.assert_array_equal(o[k],ref[sc+'Zo'][k])
        err,mincash,_=audit.audit(E,o,0,y,sc,10000.)
        rows.append(dict(area=area,gruppo=g,scenario=sc,**stats(y,mo,o),scarto=err,cassa=mincash))
        nav[sc]=y;nav[sc+'o']=o
    np.savez_compressed(D/f'{area}_{g}_base.npz',**nav)
    return rows
def pool(fn,groups=G):
    with ProcessPoolExecutor(max_workers=int(os.getenv("WORKERS","6")),mp_context=mp.get_context('fork')) as p:
        return [r for result in p.map(fn,groups) for r in result]
def base():
    start=time.time();rows=[]
    for m in AREAS:
        environment(m)
        rows+=pool(check)
        print(m,len(rows),time.time()-start,flush=True)
    t=save(rows,'basi',True)
    fields=['finale','calo','stallo','triennio','ord22','forti','altri69','ordini','spese'];ix=['area','gruppo','scenario']
    z=pd.read_csv('g9priv/conti_tutti.csv').query("modello=='Z'").set_index(ix).sort_index()[fields]
    a=t.set_index(ix).sort_index()[fields];assert len(a)==558 and a.index.equals(z.index)
    print((a-z).abs().max())
    np.testing.assert_allclose(a,z,rtol=1.e-9,atol=1.e-8)
    d=(a-z).abs().groupby('area').max().add_prefix('scarto_')
    save(d.join(t.groupby('area').agg(conti=('finale','size'),cassa_min=('cassa','min'),errore=('scarto','max'))).reset_index(),'controlli')
    save(t[t.gruppo=='FULL'],'base')
if __name__=='__main__':base()
