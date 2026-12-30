"""Verifica di F20 indipendente dal codice di stima e dalla simulazione."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import sys,csv
sys.path.insert(0,str(Path('f19/revisione').resolve()))
import replica as old
assert Path(old.__file__).resolve()==Path('f19/revisione/replica.py').resolve()
assert __debug__
EPS=1e-12
REG='BELVP'
WAIT=np.array([0,1,3,5])

def ridge(x,y,elapsed,half):
    # Eliminazione dell'intercetta mediante centratura ponderata. Soluzione SVD con pesi.
    wt=np.power(2.,-elapsed/half)
    a=x[:,1:]
    xm=np.average(a,axis=0,weights=wt)
    ym=np.average(y,axis=0,weights=wt)
    norm=np.sqrt(wt)[:,None]
    u,d,vt=np.linalg.svd((a-xm)*norm,full_matrices=False)
    b=(vt.T*(d/(d*d+30)))@u.T@((y-ym)*norm)
    return np.vstack([ym-xm@b,b])

def acceleration(e,z):
    h=z[:,0].astype(int)[:,None]
    tick=z[:,2:4].astype(int)
    end=(h-1,tick)
    def returns(n):
        start=(h-n-1,tick)
        return np.where((h>n)&e['ok'][end]&e['ok'][start],
                        e['op'][end]/e['op'][start]-1.,0.)
    r5=returns(5)
    r21=returns(21)
    acc=(r21>=.10)&(r5>np.maximum(0,r21*5/21))
    # Il segno indica quale gamba è in accelerazione, con spareggio a cinque sedute.
    hot=np.where(acc,r5,0.)
    return np.sign(hot[:,0]-hot[:,1]).astype(int),acc

def forecast(x,pairs,fam,params,coef):
    v,_=old.predict((pairs,fam[pairs]),x,*params)
    return np.stack((v[:,2,1:],x@coef[0],x@coef[1]),axis=1)

def refit(e,lag,prev,cur,r):
    z=prev['z']
    x,y=old.labels(e,z,prev,lag,r)
    f=old.histories(z,x,y,prev['fam'],e['mo'],prev,r)
    for k in ('z','x','y'):
        np.testing.assert_array_equal(prev[k],cur[k])
    h,k=z[:,:2].T.astype(int)
    months=np.digitize(h,e['mo'])-1
    n=len(f)
    # Tre stimatori e tre durate, con tre uscite nette e tre asimmetriche.
    coef=np.zeros((n,2,23,6))
    pred=np.full((len(z),3,6),np.nan)
    mean=np.zeros((n,3))
    bias=np.zeros((n,3,3))
    err=np.zeros_like(bias)
    mse=np.full((n,3),np.nan)
    winner=np.zeros(n,int)
    ready=np.zeros(n,bool)
    for t,beg in enumerate(e['mo'][:-1]):
        done=np.flatnonzero(k+15<=beg)
        if f[t] is None:
            assert len(done)<12
            continue
        assert np.all(months[done]<t) and len(done)>=12
        vals=y[done,1:]
        mean[t]=np.mean(vals[:,:3],axis=0)
        for j,half in enumerate((252.,63.)):
            coef[t,j]=ridge(x[done],vals,beg-k[done],half)
        mature=done[np.isfinite(pred[done,0,0])]
        assert np.isfinite(pred[mature]).all()
        assert len(mature)==prev['count'][t,1]
        here=np.flatnonzero(months==t)
        if len(here):
            pred[here]=forecast(x[here],z[here,2:4].astype(int),prev['fam'],f[t],coef[t])
        if len(mature)<8:
            continue
        ready[t]=True
        a=mature[-24:]
        dif=y[a,None,1:4]-pred[a,:,:3]
        # Il fattore temporale comune ai pesi si annulla nella normalizzazione.
        weights=2.**((k[a]-k[a[-1]])/126.)
        mse[t]=np.average(np.mean(dif**2,axis=2),weights=weights,axis=0)
        winner[t]=np.argmin(mse[t])
        last=dif[-12:]
        bias[t]=last.sum(axis=0)/(len(last)+8)
        err[t]=np.sqrt(np.mean(last*last,axis=0))
    assert np.isfinite(pred[:,0,0]).sum()==r['previsioni_interne']
    assert np.sum(ready)==r['mesi_con_selezione']
    for i,tag in enumerate(('f19','lenta','rapida')):
        r['mesi_'+tag]=int(np.sum(ready&(winner==i)))
    r['max_F19']=old.check(pred[:,0],prev['pred'][:,2,1:])
    checkfit(cur,r,coef,pred,mean,bias,err,mse,winner,ready,f)
    return f,coef,mean,bias,err,winner,ready

def checkfit(cur,r,coef,pred,mean,bias,err,mse,winner,ready,f):
    for name,value in [('coef',coef),('pred',pred),('mean',mean),('bias',bias),('rmse',err),('loss',mse)]:
        r['max_'+name]=old.check(cur[name],value)
    assert np.array_equal(cur['choice'],winner),np.nonzero(cur['choice']!=winner)
    assert np.array_equal(cur['count'][:,1]>=8,ready)
    assert np.array_equal(cur['count'][:,0]>=12,[v is not None for v in f])

def decisions(e,lag,z,fam,ref):
    # Su ciascuna riga classifichiamo le tre durate e ricostruiamo tutti i filtri.
    f,coef,mean,bias,err,winner,ready=ref
    months=np.digitize(z[:,0],e['mo'])-1
    x,_=old.extra(e,z,lag)
    pairs=z[:,2:4].astype(int)
    res=np.zeros((len(z),9),int)
    res[:,7]=-1
    direction,flags=acceleration(e,z)
    res[:,5:7]=flags
    for t in np.unique(months):
        if f[t] is None:continue
        pos=np.flatnonzero(months==t)
        p=forecast(x[pos],pairs[pos],fam,f[t],coef[t])
        net,score=np.split(p,2,axis=2)
        threshold=mean[t].clip(min=0.)
        rank=np.argsort(-score,axis=2,kind='stable')
        top=rank[:,:,0]
        nn,mm=np.indices(top.shape)
        proposal=np.where(score[nn,mm,top]>0,WAIT[1+top],0)
        surplus=net-threshold
        passes=surplus>EPS
        res[pos,0]=proposal[:,0]*passes[nn,mm,top][:,0]
        res[pos,7]=winner[t]
        res[pos,8]=proposal[:,0]
        if not ready[t]:continue
        after=passes&(surplus+bias[t]-.25*err[t]>EPS)
        voted=proposal*after[nn,mm,top]
        res[pos,1]=voted[:,0]
        w=winner[t]
        res[pos,2]=voted[:,w]
        # Priorità all'accelerazione più veloce. Per il detenuto si passa alla
        # successiva utilità positiva se la migliore manca i due vincoli netti.
        survives=after[:,w]&(score[:,w]>0)
        alt=np.zeros(len(pos),int)
        for option in rank[:,w].T:
            use=(alt==0)&survives[np.arange(len(pos)),option]
            alt[use]=WAIT[option[use]+1]
        res[pos,3]=np.select([direction[pos]<0,direction[pos]>0],[0,alt],default=voted[:,w])
    res[:,4]=res[:,3]
    assert not np.any((res[:,1]>0)&(res[:,1]!=res[:,0]))
    assert np.all(res[direction<0,3]==0)
    return res

def totals(rows):
    return {k:(max if k.startswith('max_') else min if k=='embargo_min' else sum)(r[k] for r in rows) for k in rows[0] if k not in ('area','gruppo','ritardo')}

def inspect(e,lag,g,m,actions,nav,orders):
    with np.load(f'sim19/{m}_{g}_c{lag}_fit.npz') as f:prev=dict(f)
    with np.load(f'sim20/{m}_{g}_c{lag}_fit.npz') as f:cur=dict(f)
    count=cur['count']
    assert np.array_equal(count,prev['count'])
    z=prev['z']
    r=dict(area=m,gruppo=g,ritardo=lag,eventi=len(z),mesi_attivi=0,mesi_con_selezione=0,
           embargo_min=100000,ambiguita=0,coppie_attesa_equivalente=0,max_beta=0.,max_netto=0.,riscontri_netti=0)
    ref=refit(e,lag,prev,cur,r)
    common=decisions(e,lag,z,prev['fam'],ref)
    checklogs(cur,common,r)
    if actions is not None:
        block=[(f'{p}_{g}_{s}{lag}_{rule}',actions[f'{p}_{g}_{s}{lag}_{rule}'])
               for p in (['lungo','breve'] if g=='FULL' else ['lungo']) for s in ('c','s') for rule in REG]
        ext=np.vstack([q for name,q in block])
        which=np.concatenate([np.repeat(REG.index(name[-1]),len(q)) for name,q in block])
        simu=decisions(e,lag,ext,prev['fam'],ref)
        picked=simu[np.arange(len(simu)),which]
        r['conti_confrontati']=len(block)
        r['scelte_esterne']=len(picked)
        r['attese_esterne']=int((picked>0).sum())
        r['scelte_diverse']=int(np.sum(picked!=ext[:,-1]))
        assert not r['scelte_diverse'],(m,g,lag,np.where(picked!=ext[:,-1]))
        main=which==4
        r['occasioni_P']=int(main.sum())
        r['rinvii_P']=int((picked[main]>0).sum())
        r['immediati_P']=int((picked[main]==0).sum())
        r['immediati_P_senza_stima']=int((main&(simu[:,7]<0)).sum())
        # Decisioni esterne P in cui la data avrebbe subìto un rinvio con il vecchio modello.
        r['F19_rinvia_su_P']=int((main&(simu[:,8]>0)).sum())
        r['P_blocca_rinvio_F19']=int((main&(simu[:,8]>0)&(picked==0)).sum())
        r['P_rinvia_su_immediato_F19']=int((main&(simu[:,8]==0)&(picked>0)).sum())
        r['veto_accelerazione_P']=int((main&(simu[:,3]==0)&(simu[:,2]>0)).sum())
        r['recupero_accelerazione_P']=int((main&(simu[:,3]>0)&(simu[:,2]==0)).sum())
        old.direct(e,z,prev,block,g,lag,nav,orders,r)
    return r

def checklogs(cur,common,r):
    a=cur['step']
    r['divergenze_comuni']=int((a!=common).any(axis=1).sum())
    assert np.array_equal(a,common),(r['area'],r['gruppo'],r['ritardo'],np.nonzero(a!=common))
    r['comuni_F19']=int((common[:,8]>0).sum())
    for i,rule in enumerate(REG[:4]):
        r['comuni_'+rule]=int((common[:,i]>0).sum())

def branches(m,g,lag,e,actions,nav,orders,rami):
    out=[]
    for tag in ('c','s'):
        mark=f'lungo_{g}_{tag}{lag}_'
        key=mark+'P'
        z=actions[key]
        q=rami[key]
        v=nav[key]
        o=orders[key]
        h,k=z[:,:2].T.astype(int)
        assert np.all(np.diff(k)>0) and q.shape==(len(z),5,3)
        ok=k+10<len(v)
        assert np.isfinite(q[ok]).all() and np.isnan(q[~ok]).all()
        assert np.all(q[ok,:,0]>0) and np.all(q[ok,:,1]>=0)
        span=q[ok,:,2]
        assert np.array_equal(span[:,1:4],np.minimum(span[:,3:4],WAIT[1:]))
        assert (span[:,1]==1).all() and not span[:,[0,4]].any()
        equals=0
        for a,b in [(1,2),(2,3)]:
            j=ok&(q[:,a,2]==q[:,b,2])
            np.testing.assert_array_equal(q[j,a],q[j,b])
            equals+=int(j.sum())
        assert np.isin(z[:,-1],WAIT).all()
        # Quando il seguito non ha rinvii P, confrontare con il saldo a dieci aperture.
        act=k[z[:,-1]>0]
        j=np.where(ok&(np.searchsorted(act,k+10)==np.searchsorted(act,k+1)))[0]
        col=np.searchsorted(WAIT,z[j,-1])
        np.testing.assert_array_equal(q[j,col,0],v[k[j]+10])
        for i,c in zip(j,col):
            fee=o['fee'][(o['day']>=k[i])&(o['day']<k[i]+10)].sum()
            assert abs(fee-q[i,c,1])<1e-10
        # Fino al primo rinvio P la storia è quella di g.
        valid=ok&(k<=(act.min() if len(act) else len(v)))
        np.testing.assert_array_equal(q[valid,0,0],nav[mark+'g'][k[valid]+10])
        # Se gli eseguiti e saldi pregressi coincidono con Z, confrontare anche il ramo senza g.
        zz=nav[mark+'Z'];oo=orders[mark+'Z']
        y0=0
        for i in np.flatnonzero(valid):
            cut=k[i]
            if not np.array_equal(zz[:cut+1],v[:cut+1]):break
            if not np.array_equal(oo[oo['day']<cut],o[o['day']<cut]):break
            np.testing.assert_allclose(q[i,4,0],zz[cut+10],rtol=0,atol=1.e-9)
            y0+=1
        out.append(dict(area=m,gruppo=g,scenario=tag+str(lag),occasioni=len(k),concluse=int(ok.sum()),
                        interrotte_equivalenti=equals,repliche_conto=len(j),
                        repliche_con_rinvio=int((col>0).sum()),repliche_g=int(valid.sum()),repliche_Z=y0))
    return out

def area(m,preview=False):
    with np.load(f'sim8/{m}_mercato.npz') as data:
        e={v:data[v] for v in ['mo','ok','op','pc','med','div','bm','days']}
    assert np.array_equal(np.unique(e['days'].astype('datetime64[M]'),return_index=True)[1],e['mo'])
    with ExitStack() as stack:
        actions=nav=orders=rami=None
        if not preview:
            actions,nav,orders,rami=[stack.enter_context(np.load(f'sim20/{m}_{x}.npz')) for x in ('azioni','nav','ordini','rami')]
            assert len(actions.files)==32*4*len(REG)
            assert len(rami.files)==31*4
        rows=[];test=[]
        for g in old.GR:
            for lag in (1,2):
                if preview and not Path(f'sim20/{m}_{g}_c{lag}_fit.npz').exists():continue
                rows.append(inspect(e,lag,g,m,actions,nav,orders))
                if not preview:
                    test.extend(branches(m,g,lag,e,actions,nav,orders,rami))
    if rows:print(m,len(rows),totals(rows),flush=True)
    return rows,test

def save(rows,name):
    with open(Path(__file__).with_name(name),'w',newline='') as out:
        writer=csv.DictWriter(out,rows[0].keys());writer.writeheader();writer.writerows(rows)

if __name__=='__main__':
    args=sys.argv[1:]
    preview='--prova' in args
    areas=[n for n in args if n!='--prova'] or ['TR','USA','EU']
    assert all(n in ['TR','USA','EU'] for n in areas)
    out=[];extra=[]
    for m in areas:
        rows,check=area(m,preview)
        out.extend(rows);extra.extend(check)
    if not preview:
        if areas==['TR','USA','EU']:
            save(out,'verifica.csv')
            save(extra,'rami.csv')
        print(totals(out),flush=True)
