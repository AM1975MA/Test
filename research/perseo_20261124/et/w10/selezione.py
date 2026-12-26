"""W10. Rigenerazione dei bersagli, selezione interna ed esecuzione dei conti."""
import warnings,sys
import numpy as np,pandas as pd
import conto,pesi
import conto_test as ct
from conto_test import model,co,B,R
warnings.filterwarnings('ignore',category=RuntimeWarning)
def locale(m,z):
 q=z.q;n=z.n;c=z.cash
 with np.load(B/f'{m}_fit.npz') as res:ix=res['I'];pairs=res['pair']
 with np.load(f'inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
    assert np.array_equal(raw['names'],q['tickers'][:-2])
    offset=pd.DatetimeIndex(raw['dates']).get_loc(z.days[0])
    l=np.log(raw['close']);o=np.log(raw['open'])
 lr=np.diff(l,axis=0,prepend=np.nan)
 pesi.offset=offset;pesi.l=l;pesi.mom=np.clip(o[1:]-l[:-1],-.1,.1)+np.clip(l[1:]-o[1:],-.1,.1)
 day=np.arange(ix[0],n)
 for h,tag in enumerate(['R10','R01','R100']):
    pp=pairs[:,h];p=pp[ix.searchsorted(day,'right')-1]
    rho=pesi.corr(lr[offset+day[:,None,None]-np.arange(63,0,-1)[None,:,None],p[:,None,:]])
    mode=np.zeros(n,'u1');mode[ix[0]:]=rho<.7
    wt=pesi.weights(ix,pp,pp,np.zeros(len(ix),bool),rho[ix-ix[0]])
    pair=np.ascontiguousarray(np.where((wt[:,0]<.5)[:,None],pp[:,::-1],pp))
    u=np.maximum(wt[:,0],1-wt[:,0])
    ret=lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],pair[:,None,:]]
    both=np.isfinite(ret).all(2);s=np.nanstd(np.where(both[:,:,None],ret,np.nan),axis=1,ddof=1)
    state=2*(u>.7)+((s[:,0]>s[:,1])|(both.sum(1)<42))
    info=np.c_[u,u,state,wt[:,1]]
    for code in ('UNICA','E0013','E0414'):
        e=code!='UNICA';digit=model.digit(code[1:] if e else '0000')
        vec=[ix,pair,info,q['C'],q['low_observed'],q['width'],q['recover'],digit,np.zeros(len(ix),'u1'),np.ones(len(ix))]
        assert all(v.flags.c_contiguous for v in vec) and ix.dtype==pair.dtype==np.int64
        ids=np.empty((n,2),'i8');w=np.empty((n,2))
        model.ctrail(n,c+2,z.start,int(ix[0]),len(ix),*[t.ctypes.data for t in vec],2 if e else 1,0,1,1,ids.ctypes.data,w.ctypes.data)
        ids[:ix[0]]=c;w[:ix[0]]=0.
        yield tag+'_'+code,(ids,w,mode,np.full(n,e),q['g'],np.ones(n,bool)),ix,pp
def storici(m,z,pred):
 for name in ('UNICA','E0013','E0414','S11'):
    rec=co.recipes[name];t=model.path(m,0,rec.typ)
    ids,w=co.apply(t,pred,rec,output=True)
    dist,cap,shock=co.inputs(z,t,name)
    yield 'H_'+name,(ids,w,t.mode,np.full(z.n,rec.brake),cap,np.full(z.n,shock)),z.ix,t.ids
def draw(v):return (1-v/np.maximum.accumulate(v)).max()
def choose(stats,keys):
 base=keys[0];winner=base
 for key in keys[1:]:
    if stats[key][1]<=stats[base][1]+1.e-12 and stats[key][0]>stats[winner][0]+1.e-7:winner=key
 return winner
def merge(keys,lib,mo,n):
 k=np.clip(np.searchsorted(mo[48:],np.arange(n),side='right')-1,0,len(keys)-1)
 return tuple(np.stack([lib[key][j] for key in keys])[k,np.arange(n)] for j in range(6))
def area(m,pred):
 z=model.market(m);n=z.n;q=z.q;d=z.days;mo=np.flatnonzero(~d.to_period('M').duplicated())
 start=mo[48];end=n-1;assert len(mo)==83 and mo[-1]==end
 def run(g,a,b,**kw):
    ids,w,mode,br,cap,shock=g
    dist=q['dist'] if br.all() else .055 if not br.any() else np.where(br[:,None],q['dist'],.055)
    return conto.simula(m,ids,w,mode,dist,cap,a,b,shock=shock,**dict(dict(intere=1,slip=10),**kw))
 lib={};gated={};bad=[];targets={}
 with np.load(B/f'maschere_{m}.npz') as mask:
    assert np.array_equal(mask['dates'],q['dates']) and np.array_equal(mask['tickers'],q['tickers'])
    ok=mask['robust']
 for key,g,ix,pp in [*locale(m,z),*storici(m,z,pred)]:
    lib[key]=g
    keep=(ok[ix[:,None],pp]|(pp>=z.cash)).all(1)
    for k,p,t in zip(ix,pp,keep):bad.append([m,key,d[k],q['tickers'][p[0]],q['tickers'][p[1]],t])
    gate=keep[np.maximum(0,ix.searchsorted(np.arange(n),'right')-1)]
    gated[key]=(g[0],g[1]*gate[:,None],*g[2:])
    for nam,arr in zip(['ids','weights','mode','brake','cap','shock'],g):targets[key+'_'+nam]=arr
 pd.DataFrame(bad,columns='area modello data primo secondo ammessa'.split()).to_csv(B/f'{m}_coppie.csv',index=False)
 keys=list(lib);assert len(keys)==13
 Y={k:run(lib[k],mo[27],end)[0] for k in keys}
 logs=[];selection={'Locale':[],'Esteso':[]};cuts=[]
 for b in range(48,82):
    cut=mo[b-1];assert cut<mo[b]-5
    stats={}
    for key in keys:
        v,f,_=run(lib[key],mo[27],cut)
        err=abs(Y[key][:len(v)]-v).max()
        assert err<1e-7 and f['day'].max()<cut
        stats[key]=(v[-1],draw(v))
        logs.append([m,d[mo[b]],d[cut],key,*stats[key],err])
    for name,pool in zip(selection,[keys[:9],keys]):
        win=choose(stats,pool);selection[name].append(win)
        cuts.append([m,d[mo[b]],d[cut],name,win,*stats[win]])
 pd.DataFrame(logs,columns='area mese fino strategia saldo DD errore_prefisso'.split()).to_csv(B/f'{m}_interni.csv',index=False)
 pd.DataFrame(cuts,columns='area mese fino selettore scelta saldo DD'.split()).to_csv(B/f'{m}_scelte.csv',index=False)
 for name,sel in selection.items():
    lib[name]=merge(sel,lib,mo,n);gated[name]=merge(sel,gated,mo,n)
 print(m,'scelte',pd.DataFrame(selection).apply(pd.Series.value_counts),flush=True)
 scen={'base':{},'frazioni':dict(intere=0,slip=0),'ritardo1':dict(lag=1),'ritardo2':dict(lag=2),
       'costi30':dict(bp=30),'stop50':dict(slip=50),'volume1':dict(volume=.01),
       'combinato':dict(volume=.01,lag=1,bp=30,slip=50),'ammissibili':{}}
 if m=='TR':scen.update(rettificate=dict(nominale=False),nominali_frazioni=dict(nominale=True,intere=0,slip=0))
 rows=[];curves={};orders={};monthly=[]
 for key,g in lib.items():
    for scenario,args in scen.items():
        a=gated[key] if scenario=='ammissibili' else g
        nav,f,lim=run(a,start,end,**args)
        if scenario=='base':
            for j in range(49,82):
                v,ff,_=run(a,start,mo[j])
                np.testing.assert_array_equal(v,nav[:len(v)])
                np.testing.assert_array_equal(ff,f[f['day']<mo[j]])
        i=f['day'];ids=f['id'];assert i.min()>=start and i.max()<end
        if args.get('intere',1):assert np.array_equal(f['qty'],np.rint(f['qty']))
        yr=(d[end]-d[start]).days/365.2425
        lab=key+'_'+scenario;curves[lab]=nav;orders[lab]=f
        rows.append([m,key,scenario,100*((nav[-1]/10000)**(1/yr)-1),100*draw(nav),nav[-1],len(f),sum(f['stop'].astype(int)),f['fee'].sum(),lim])
        for j,r in enumerate(np.diff(np.log(nav[mo[48:]-start]))):monthly.append([m,key,scenario,str(d[mo[48+j]].to_period('M')),r])
 df=pd.DataFrame(rows,columns='area modello scenario CAGR DD finale ordini stop costi limitati'.split())
 df.to_csv(B/f'{m}_conti.csv',index=False)
 pd.DataFrame(monthly,columns='area modello scenario mese logret'.split()).to_csv(B/f'{m}_mesi.csv',index=False)
 for label,info in [('nav',curves),('ordini',orders),('obiettivi',targets)]:np.savez_compressed(B/f'{m}_{label}.npz',**info)
 print(df.query("scenario=='base'").round(2).to_string(index=False),flush=True)
if __name__=='__main__':
 pred=model.train(('NO_CLUSTER',0))
 np.testing.assert_allclose(pred,ct.pred,rtol=0,atol=1.e-12,equal_nan=True)
 for month in pd.period_range('2024-01','2026-10',freq='3M'):
    k=month.ordinal;x=pred[:,:12].copy();t=(x[:,9]>=k)&(x[:,9]<k+3)
    x[x[:,10]>=k,6:9]=np.nan;x[x[:,9]>=k+3,:9]=np.nan
    np.testing.assert_allclose(model.from_pairs(x)[t,12:],pred[t,12:],atol=1.e-12,rtol=0,equal_nan=True)
 np.save(B/'s11.npy',pred)
 for m in sys.argv[1:] or ['TR','USA','EU']:area(m,pred)
