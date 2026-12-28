"""W37. Etichette economiche isolate. La fase di stima riapre gli effetti solo alla maturazione."""
from pathlib import Path
import sys,os,inspect,itertools
P=Path(__file__).resolve().parent
Q=P/'privato'
sys.path.insert(0,str(P.parent/'W36'))
from incroci import flex
import conto36 as w
from conto36 import np,pd,mp,old,CAP,setup,metric,hashlib,aree,gruppi
basi=['BP','TEMPI','RELATIVA']
contesti=list(itertools.product(range(3),range(2),range(2)))
sizes=np.array([.25,.5,1.])
def salva(k,x,columns=None):pd.DataFrame(x,columns=columns).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def carica(g,m):
    z,a,b,*_=setup(g,m)
    z2,d,fer,state,dist=old.mot.setup(g,m)
    end=z['mo'][-1]
    stop=old.liq.R.proposte(z2,d,fer,state,dist,end)[0]['STOP'][6]
    for name in basi:
        for i in [0,2,3,4,5]:np.testing.assert_equal(b[name][i],b['BP'][i])
        assert (b[name][1][:-1]>=0).all()
    return z,a,[b[k] for k in basi],stop
def piano(b,stop,ctx):
    j,s,e=ctx
    pl=list(b[j]);pl[1]=pl[1].copy()
    if s:pl[6]=stop
    return tuple(pl)
def motore():
    # Espone lo stato completo prima degli ordini del giorno k, prima del dividendo.
    src=inspect.getsource(w.engine).replace('def engine(policy):','def source(policy):').replace('return old.mot.mot.build(src)','return src')
    env=dict(w.__dict__);exec(src,env)
    src=env['source'](2).replace('if wanted>0:', 'if wanted>0 and (dist.rinvio[h] or j in deferred):')
    names='cash,pending,urgent,pos,gates,cd,last,last_f,last_cash,acc,force,deferred'
    take='cash,pending.copy(),urgent.copy(),pos.copy(),gates.copy(),cd,last.copy(),last_f,last_cash,acc,force,deferred.copy()'
    oldtext='    for k in range(start,end+1):'
    changes="""    branch=dist.snap
    if branch is not None:
        NAMES=branch
        NAMES=TAKE
    for k in range(dist.begin,end+1):
        if branch is None and dist.is_review[k]:
            dist.states[k]=(TAKE)""".replace('NAMES',names).replace('TAKE',take)
    assert src.count(oldtext)==1
    src=src.replace(oldtext,changes).replace('nav=np.empty(end-start+1)','nav=np.empty(end-dist.begin+1)').replace('nav[k-start]','nav[k-dist.begin]')
    return old.mot.mot.build(src)
replay=motore()
def evalua(m,pl,end,switch,keep,save=False):
    ids,wt,mode,br,cp,shock=pl[:6]
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
    dist.rinvio=switch
    v,f,lim=flex(m,ids,wt,mode,dist,cp,0,end,1,15,10,1,.10,shock)
    er=CAP.check(m,0,end,v,f,dist,1,15,10,.1)
    assert keep[f['id']].all() and (v>0).all() and er<1.e-7
    return v,f,lim,er
def eventi(m,g,z,a,b,stop,ctx):
    base,s,delay=ctx;pl=piano(b,stop,ctx);end=z['mo'][-1]
    ix=a['ix'];N=len(ix);ids,wt,mode,br,cp,shock=pl[:6]
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool));dist.rinvio=np.full(end,delay)
    dist.begin=0;dist.snap=None;dist.states={};dist.is_review=np.zeros(end+1,bool)
    dist.is_review[ix+1]=True
    def simulate(en):
        return replay(m,ids,wt,mode,dist,cp,0,en,1,15,10,1,.10,shock)[:2]
    v,f=simulate(end)
    orig='rinvio' if delay else 'cap_rit'
    vc,fc,*_=w.run(m,'BP',pl,end,orig)
    np.testing.assert_array_equal(v,vc);np.testing.assert_array_equal(f,fc)
    assert z['keep'][f['id']].all()
    # La quantità cambia da t fino alla prossima revisione al più per 5 sedute.
    active=(wt[ix]>0)&np.isfinite(a['pred'][:,0,:,0])
    rows,cols=np.where(active&((ix[:,None]+8)<=end))
    y=np.full((N,2,3),np.nan)
    toll=y.copy();ord_delta=y.copy();loss=y.copy()
    range_f=np.searchsorted(f['day'],np.arange(end+1))
    checks=0;restored=0
    selected={0,len(rows)//2,len(rows)-1}
    for l,(i,c) in enumerate(zip(rows,cols)):
        t=ix[i];k=t+1;val=t+8
        until=min(t+5,ix[i+1] if i+1<N else end)
        dist.begin=k;dist.snap=dist.states[k]
        other=f[range_f[k]:range_f[val]]
        ref=v[k:val+1]
        if l%17==0:
            vu,fu=simulate(val)
            assert np.array_equal(vu,ref) and np.array_equal(fu,other)
            restored+=1
        bw=wt[t:until,c].copy()
        for j,size in enumerate(sizes):
            wt[t:until,c]=bw*(1-size)
            vv,ff=simulate(val)
            assert vv[0]==ref[0] and vv.min()>0
            y[i,c,j]=(vv[-1]-v[val])/v[k]*1e4
            if j==1:
                toll[i,c,j]=(ff['fee'].sum()-other['fee'].sum())/v[k]*1e4
                ord_delta[i,c,j]=len(ff)-len(other)
                loss[i,c,j]=(vv.min()-ref.min())/v[k]*1e4
            if l in selected and j==(l%3):
                vx,fx,*_=w.run(m,'BP',pl,val,orig)
                assert np.array_equal(vx[:k+1],v[:k+1]) and np.array_equal(vx[k:],vv)
                assert np.array_equal(fx[fx['day']>=k],ff)
                checks+=1
        wt[t:until,c]=bw
    assert np.isfinite(y).sum()==3*len(rows)
    return y,np.stack([toll[:,:,1],ord_delta[:,:,1],loss[:,:,1]],axis=-1),v,[len(rows),checks,restored,len(f)]
def job(job):
    g,m=job;z,a,b,stop=carica(g,m)
    with np.load(w.Q/f'run_{g}_{m}.npz') as ar:
        orig=ar['v3'][ar['r3'][:3]];delayed=ar['v5'][ar['r5'][1]]
    yy=[];dd=[];vals=[];stats=[]
    for ctx in contesti:
        y,d,v,st=eventi(m,g,z,a,b,stop,ctx)
        if ctx[1:]==(0,0):np.testing.assert_array_equal(v,orig[ctx[0]])
        if ctx==(2,0,1):np.testing.assert_array_equal(v,delayed)
        yy.append(y);dd.append(d);vals.append(v);stats.append(st)
    np.savez_compressed(Q/f'effetti_{g}_{m}.npz',y=yy,aux=dd,base=vals,contesti=contesti,ix=a['ix'],mo=z['mo'],dates=z['dates'],controlli=stats)
    row=[g,m,*np.sum(stats,axis=0)]
    print(*row,flush=True)
    return row
def batch(fn):
    old.mot.mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
        return pool.map(fn,[(g,m) for g in (sys.argv[1:] or gruppi) for m in aree],chunksize=1)
if __name__=='__main__':
    data=batch(job)
    if not sys.argv[1:]:salva('verifica_effetti',data,'gruppo area casi repliche_integrali ripristini ordini_base'.split())
