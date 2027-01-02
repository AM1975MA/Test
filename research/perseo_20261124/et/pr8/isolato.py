"""PR8 C. Ristima locale separata dai piani ereditati. Avviare in un processo nuovo per pannello."""
from pathlib import Path
import sys,os,inspect,gc,time
base=Path(__file__).resolve().parents[1];pv=base/'priv8'
os.chdir(base/'tmp8x/tri');sys.path.insert(0,str(Path.cwd()))
import selezione as sl,griglia as gr,conto as ct,cluster
import numpy as np,pandas as pd
def patch(src,old,new):
    assert src.count(old)==1,old
    return src.replace(old,new)
def predisponi():
    # Calcolo dei segnali sui prezzi rettificati. Contabilità nominale PR6 isolata per titolo.
    code=inspect.getsource(gr.grid)
    code=patch(code,'barre.trail(q);stima08.BEGIN=d[mo[24]];barre.brake(q,params())','barre.trail(q);q["dist"]=np.full_like(q["O"],.055)')
    code=code[:code.index(' cl=c.loc[d]')]+""" ar=tuple(data['x_'+k] for k in ['op','lo','pc','ok','conf','med','div'])
"""+code[code.index(' ix=np.r_'):]
    code=patch(code,'motore.prepara(q,ar,v.loc[d].values)','motore.prepara(q,ar,data["x_vol"])')
    exec(code,vars(gr))
    # Nessun esempio o calibrazione proveniente dall'esterno, flip S11 disattivato in entrambi i lati.
    code=inspect.getsource(sl.proposals)
    code=code[:code.index(' s11=')]+""" flip=np.zeros(len(z.ix),'u1')
"""+code[code.index(' q=z.q;lib='):]
    exec(code,vars(sl))
    # Variante gerarchica e controllo diretto condividono l'orizzonte di 63 osservazioni.
    code=inspect.getsource(sl.iniziale)
    code=patch(code,'    z.p=p','    z.origin=p;z.p=p')
    code=patch(code,'    p=w19.histplan','    z.input=b\n    p=w19.histplan')
    exec(code,vars(sl))
    gr.S['n0']=(0,1.,15,10)
def alternative(z,lab):
    b=z.input
    for e in b.events:
        h=e.h
        with np.errstate(all='ignore'):
            m=b.l[h-1]-b.l[h-64]
        v=e.av[:z.N]&np.isfinite(m)&(np.isfinite(b.lr[h-126:h,:z.N]).sum(0)>=100)
        adv=np.nanmedian(z.V[h-63:h]*z.L[h-63:h],axis=0)
        # Una linea per famiglia, scelta solo coi controvalori precedenti, poi ordine anagrafico.
        idx=np.flatnonzero(v);idx=idx[np.argsort(-np.nan_to_num(adv[idx]),kind='stable')]
        ids=idx[np.unique(z.families[idx],return_index=True)[1]]
        direct=ids[np.lexsort((ids,-m[ids]))]
        obs=b.lr[h-126:h,:z.N]
        if lab=='gruppi':
            mask=np.zeros(z.N,bool);mask[ids]=True
            lines,groups,_=cluster.cluster_sample(obs,mask);leaders=[]
            for g in np.unique(groups):
                ix=lines[groups==g]
                if len(ix)<2:continue
                rr=obs[:,ix];norm=np.nan_to_num(rr-np.nanmean(rr,0));norm/=np.linalg.norm(norm,axis=0)
                ctr=norm.mean(1);error=((norm-ctr[:,None])**2).sum(0)
                rep=ix[np.lexsort((ix,np.round(error,12)))[0]]
                leaders.append((-np.median(m[ix]),rep))
            assert len(leaders)>=2
            order=np.array([r for _,r in sorted(leaders)])
        else:order=direct
        e.init=[*order[:2],b.n,b.n+1];e.ra=order;e.order=order;e.mo=order
        e.row.changed=False
        assert len(set(e.init))==4
    return sl.w19.histplan(b,np.r_[z.av,False,False])
def main(label,lab,perturb=0):
    predisponi()
    t=time.time();a=dict(np.load(pv/(label+'.npz')))
    if perturb:
        # Disturbare le osservazioni future, mai il calendario. Controllare i piani precedenti.
        for k in ['open','close','low','volume']:
            a[k][229+perturb:]*=np.linspace(.81,1.16,len(a['names']))[None,:]
    z=gr.grid('PR8',a)
    p=sl.iniziale(z,local=lab=='locale')
    if lab!='locale':p=alternative(z,lab)
    # La regola di ripresa deve riferirsi al piano effettivamente scelto.
    cc=pd.Series(z.L[z.o:,z.bm]);good=(cc.shift()>cc.ewm(span=21,min_periods=21,adjust=False).mean().shift())&(cc.shift()>cc.shift(6))
    rec=good.rolling(2).sum().eq(2).to_numpy()
    r5=pd.DataFrame(z.L[z.o:]).pct_change(5,fill_method=None).shift().values
    sel=p['D'][0][0,z.ix.searchsorted(np.arange(z.n),'right')-1,:2].astype(int)
    z.q['recovery']=rec&(np.column_stack([r5,np.zeros(z.n)])[np.arange(z.n)[:,None],sel].sum(1)>0)
    z.q['cooldown_rule']=np.where(z.q['recovery'],2,0)
    z=sl.proposals(z,p);z.interna='n1'
    print(label,lab,'piano',round(time.time()-t),flush=True)
    forms=ct.chain(z)
    j,w,q=forms['G6B']
    out=dict(j=j,w=w,q=q,base=sel,mo=z.mo,days=z.d.values,names=a['names'],bm=z.bm,audit8=z.audit8,audit12=z.audit12,cap=z.cap,mode=z.mode,shock=z.shock,g=z.q['g'],ud1=z.q['ud1'],uneg=z.q['uneg'],recovery=z.q['recovery'],cooldown_rule=z.q['cooldown_rule'])
    if hasattr(z,'audit64'):out.update(fit64=len(z.audit64))
    for k in ['Z','G6B']:
        for d in [2,1,0]:
            key=k+str(d);y,o=ct.verify(z,forms[k],'n'+str(d))
            out[key]=y;out[key+'o']=o
    fname=pv/(label+'_'+lab+'.npz')
    if perturb:
        old=np.load(fname)
        for k in ['j','w','q','base','cap','G6B2','G6B1','G6B0']:
            np.testing.assert_allclose(out[k][:perturb],old[k][:perturb],atol=1.e-9,rtol=0)
        print('taglio verificato',perturb,flush=True)
    else:np.savez_compressed(fname,**out)
    print(label,lab,'ok',round(time.time()-t),flush=True)
if __name__=='__main__':main(*sys.argv[1:3],int(sys.argv[3]) if len(sys.argv)>3 else 0)
