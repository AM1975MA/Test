"""F19 – verifica matematica senza importare il codice dell'esperimento."""
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import numpy as np
from pathlib import Path
import sys,csv
assert __debug__
GR=['FULL']+[f'{i:02d}{s}' for i in range(1,16) for s in 'AB']
RULES='RDCIFWAP'
def check(a,b,tol=2e-12):
    a=np.asarray(a);b=np.asarray(b)
    assert a.shape==b.shape and np.array_equal(np.isnan(a),np.isnan(b))
    delta=np.max(abs(a-b),where=np.isfinite(a),initial=0.)
    assert delta<=tol,delta
    return delta

def extra(e,z,lag):
    # L'ordine delle colonne è quello del file. Ricostruzione vettoriale su tutte le scelte.
    h,k,a,b=z[:,:4].T.astype(int)
    assert (k-h==lag).all() and (h>=0).all() and (k<e['mo'][-1]).all()
    assert (a!=b).all() and (a!=e['bm']).all() and (b!=e['bm']).all()
    assert (z[:,4:7]>0).all() and (z[:,7]>=-1e-6).all()
    price=e['pc'][k[:,None],np.c_[a,b]]
    vol=np.fmax(0.,price*e['med'][k[:,None],np.c_[a,b]])
    out=np.ones((len(z),23))
    out[:,1:4]=z[:,5:8]/z[:,4:5]
    out[:,4]=z[:,8]/.15
    out[:,5:7]=np.log10(1+vol/z[:,4:5])-2
    which=np.c_[a,b,np.full(len(a),int(e['bm']))]
    for j,(d,s) in enumerate(zip((1,5,21,63),(.02,.04,.08,.15))):
        x1=(h-1)[:,None],which
        x0=(h-d-1)[:,None],which
        ret=np.where((h[:,None]>d)&e['ok'][x1]&e['ok'][x0],e['op'][x1]/e['op'][x0]-1.,0.)
        out[:,7+4*j:11+4*j]=np.column_stack((ret[:,:2],ret[:,0]-ret[:,1],ret[:,2]))/s
        if d==21:hot=ret[:,:2]>=.10
    return np.clip(out,-3.,3.),hot

def labels(e,z,fit,lag,r):
    h,k,a,b=z[:,:4].T.astype(int)
    assert (np.diff(k)>0).all()
    full=k+10<=e['mo'][-1]
    y=fit['y'].copy()
    for name in ('y','fees','dur'):
        assert np.isfinite(fit[name][full]).all() and np.isnan(fit[name][~full]).all()
    dur=fit['dur'][full]
    assert (dur>=1).all() and (dur<=[1,3,5]).all() and (dur==dur.astype(int)).all()
    assert np.array_equal(dur,np.minimum(dur[:,2:],[1,3,5]))
    for j in (0,1):
        m=full&(fit['dur'][:,j]==fit['dur'][:,j+1])
        np.testing.assert_array_equal(y[m,j+1],y[m,j+2])
        np.testing.assert_array_equal(fit['fees'][m,j],fit['fees'][m,j+1])
        r['coppie_attesa_equivalente']+=m.sum()
    x,hot=extra(e,z,lag)
    r['max_X']=check(x,fit['x'])
    ix=np.c_[a,b][full]
    k0=k[full,None]
    r['coppie_prezzi_imputati']=(~(e['ok'][k0,ix]&e['ok'][k0+3,ix])).any(axis=1).sum()
    gross=(e['op'][k0+3,ix]+sum(e['div'][k0+j,ix] for j in range(1,4)))/e['op'][k0,ix]
    y[full,0]=-np.diff(gross,axis=1).ravel()
    net=fit['y'][:,1:4]
    y[:,4:]=net+np.maximum(0.,net)*hot[:,0:1]+np.minimum(0.,net)*hot[:,1:2]
    r['max_Y']=check(fit['y'],y)
    r['maturi_finali']=full.sum()
    return x,y

def models(x,y,age):
    beta=np.zeros((4,23,7));beta[0,0]=y.mean(axis=0)
    # Minimi quadrati sulla matrice aumentata. L'intercetta resta libera.
    for j,lam in enumerate((10.,100.,30.),1):
        root=np.ones((len(x),1)) if j<3 else 2.**(-age[:,None]/252.)
        mat=np.vstack([root*x,np.sqrt(lam)*np.eye(23)[1:]])
        rhs=np.vstack([root*y,np.zeros((22,7))])
        beta[j]=np.linalg.lstsq(mat,rhs,rcond=None)[0]
    return beta

def predict(pairs,x,beta,idx,past,resid,age):
    # Ogni coppia nuova è confrontata direttamente con le coppie già concluse.
    g=np.einsum('np,mpy->nmy',x,beta)
    est=np.empty((len(x),3,7))
    est[:,0]=g[:,idx[0],np.arange(7)]
    candidates=[g]
    for l in (0,1):
        leg=pairs[l]
        hit=((leg[:,None,:]==past[l][None,:,:])&(leg[:,None,:]>=0)).sum(axis=2)
        assert hit.shape==(len(leg),len(age))
        pred=np.repeat(est[:,l:l+1],3,axis=1)
        for j,wt in enumerate((hit,hit*2.**(-age[None,:]/126.)),1):
            pred[:,j]+=(wt@resid[:,l])/(8+wt.sum(axis=1,keepdims=True))
        candidates.append(pred)
        est[:,l+1]=pred[:,idx[l+1],np.arange(7)]
    return est,candidates

def histories(z,x,y,fam,mo,fit,r):
    h,k=z[:,:2].T.astype(int)
    months=np.digitize(h,mo)-1
    pairs=z[:,2:4].astype(int)
    pred=np.full((len(k),3,7),np.nan)
    candidate=[np.full((len(k),i,7),np.nan) for i in [4,3,3]]
    fitted=[]
    for t,beg in enumerate(mo[:-1]):
        train=np.flatnonzero(k+10<=beg-5)
        first=len(train)
        old=train[np.isfinite(pred[train,0,0])]
        assert np.array_equal(fit['count'][t],[first,len(old),k[train[-1]]+10 if first else -1])
        if first:
            r['embargo_min']=min(r['embargo_min'],int(beg-(k[train[-1]]+10)))
            assert np.isfinite(y[train]).all()
        if first<12:
            assert not fit['selection'][t].any() and not fit['coef'][t].any()
            fitted.append(None)
            continue
        r['mesi_attivi']+=1
        idx=np.zeros((3,7),int)
        if len(old)>=8:
            r['mesi_con_selezione']+=1
            keep=old[-48:]
            for l in range(3):
                se=np.square(y[keep,None,:]-candidate[l][keep])
                assert np.isfinite(se).all()
                score=se.sum(axis=0)
                idx[l]=score.argmin(axis=0)
                alternative=fit['selection'][t,l]
                if not np.array_equal(alternative,idx[l]):
                    delta=score[alternative,np.arange(7)]-score.min(axis=0)
                    assert delta.max()<1e-14,(t,l,idx[l],alternative,delta)
                    r['ambiguita']+=(alternative!=idx[l]).sum()
        assert np.array_equal(idx,fit['selection'][t]),(t,idx,fit['selection'][t])
        beta=models(x[train],y[train],beg-k[train])
        b=beta[idx[0],:,np.arange(7)].T
        r['max_beta']=max(r['max_beta'],check(fit['coef'][t],b))
        oldpairs=pairs[old]
        params=beta,idx,(oldpairs,fam[oldpairs]),y[old,None,:]-pred[old,:2],beg-k[old]
        fitted.append(params)
        cur=np.where(months==t)[0]
        if len(cur):
            pp=pairs[cur]
            fc,cand=predict((pp,fam[pp]),x[cur],*params)
            pred[cur]=fc
            for l in range(3):candidate[l][cur]=cand[l]
    r['max_previsioni']=check(fit['pred'],pred)
    r['max_medie']=check(fit['base'],candidate[0][:,0])
    r['previsioni_interne']=np.isfinite(pred[:,0,0]).sum()
    return fitted

def selections(e,fam,lag,models,block,r):
    allz=np.vstack([z for rule,z in block]);rules=np.concatenate([np.repeat(rule,len(z)) for rule,z in block])
    x,_=extra(e,allz,lag)
    pairs=allz[:,2:4].astype(int)
    months=np.digitize(allz[:,0],e['mo'])-1
    wait=np.zeros(len(x),int)
    for t in np.unique(months):
        if models[t] is None:continue
        pos=np.flatnonzero(months==t)
        ids=pairs[pos]
        f,_=predict((ids,fam[ids]),x[pos],*models[t])
        value=np.stack([np.ones(len(pos)),f[:,0,0],f[:,0,2],f[:,1,2],f[:,2,2],f[:,2,5]],1)
        opt=np.column_stack([np.zeros(len(pos)),f[:,2,4:7]]).argmax(axis=1)
        for j,name in enumerate(RULES):
            m=(rules[pos]==name)
            wait[pos[m]]=3*(value[m,j]>0) if j<6 else np.take([0,1,3,5],opt[m])
    r['conti_confrontati']=len(block)
    r['scelte_esterne']=len(wait)
    r['attese_esterne']=(wait>0).sum()
    r['scelte_diverse']=(wait!=allz[:,-1]).sum()
    assert r['scelte_diverse']==0,r

def direct(e,z,fit,block,g,lag,nav,ordz,r):
    # Primo rinvio effettivo con storia invariata sino a k e senza ulteriori rinvii fino a k+10.
    # Limitato a simulazioni lunghe, ordinarie e senza g. Duplicati esclusi.
    pre=f'lungo_{g}_c{lag}_'
    baseline=nav[pre+'Z'];baseord=ordz[pre+'Z']
    keys=set()
    for name,w in block:
        if not name.startswith(pre) or name.endswith('P'):continue
        active=w[w[:,-1]>0]
        if not len(active):continue
        k=int(active[0,1]);wait=int(active[0,-1])
        if k+10>=len(baseline) or (len(active)>1 and active[1,1]<k+10):continue
        if (k,wait) in keys:continue
        keys.add((k,wait))
        i=np.flatnonzero(z[:,1]==k)
        assert len(i)==1
        i=i[0];j=(1,3,5).index(wait)
        v=nav[name];o=ordz[name]
        np.testing.assert_array_equal(z[i],active[0,:9])
        np.testing.assert_array_equal(v[:k+1],baseline[:k+1])
        np.testing.assert_array_equal(o[o['day']<k],baseord[baseord['day']<k])
        delta=(v[k+10]-baseline[k+10])/z[i,4]
        def fee(m):
            return m['fee'][(m['day']>=k)&(m['day']<k+10)].sum()
        saving=(fee(baseord)-fee(o))/z[i,4]
        r['max_netto']=max(r['max_netto'],abs(delta-fit['y'][i,j+1]),abs(saving-fit['fees'][i,j]))
        assert r['max_netto']<2e-12,r
        r['riscontri_netti']+=1

def area(m,preview=False):
    with np.load(f'sim8/{m}_mercato.npz') as data:
        e={v:data[v] for v in ['mo','ok','op','pc','med','div','bm','days']}
    assert np.array_equal(np.unique(e['days'].astype('datetime64[M]'),return_index=True)[1],e['mo'])
    if not preview:
        w=np.load(f'sim19/{m}_azioni.npz');nav=np.load(f'sim19/{m}_nav.npz');orders=np.load(f'sim19/{m}_ordini.npz')
        assert len(w.files)==32*4*8
    rows=[]
    for g in GR:
        for lag in (1,2):
            path=Path(f'sim19/{m}_{g}_c{lag}_fit.npz')
            if preview and not path.exists():continue
            with np.load(path) as u:fit=dict(u)
            z=fit['z']
            r=dict(area=m,gruppo=g,ritardo=lag,eventi=len(z),mesi_attivi=0,mesi_con_selezione=0,
                   embargo_min=100000,ambiguita=0,coppie_attesa_equivalente=0,max_beta=0.,max_netto=0.,riscontri_netti=0)
            x,y=labels(e,z,fit,lag,r)
            estimate=histories(z,x,y,fit['fam'],e['mo'],fit,r)
            if not preview:
                block=[(f'{p}_{g}_{s}{lag}_{rule}',w[f'{p}_{g}_{s}{lag}_{rule}'])
                    for p in (['lungo','breve'] if g=='FULL' else ['lungo']) for s in ('c','s') for rule in RULES]
                selections(e,fit['fam'],lag,estimate,[(name[-1],v) for name,v in block],r)
                direct(e,z,fit,block,g,lag,nav,orders,r)
            rows.append(r)
    if not preview:
        for obj in [w,nav,orders]:obj.close()
    print(m,len(rows),sum(r['eventi'] for r in rows),max(r['max_beta'] for r in rows),flush=True)
    return rows

if __name__=='__main__':
    args=sys.argv[1:]
    preview='--prova' in args
    areas=[n for n in args if n!='--prova'] or ['TR','USA','EU']
    assert all(n in ['TR','USA','EU'] for n in areas)
    records=[row for m in areas for row in area(m,preview)]
    if not preview:
        name='verifica.csv' if len(areas)==3 else 'verifica_'+'_'.join(areas)+'.csv'
        with open(Path(__file__).with_name(name),'w',newline='') as out:
            writer=csv.DictWriter(out,records[0].keys());writer.writeheader();writer.writerows(records)
        print({k: (min if k=='embargo_min' else max if k.startswith('max_') else sum)(r[k] for r in records)
               for k in records[0] if k not in ['area','gruppo','ritardo']})
