"""HF05. All risk probabilities are frozen HF04 forecasts. Magnitudes use past, closed episodes only."""
from pathlib import Path
import sys,hashlib
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path('../hf_margine').resolve()))
import margine as h
from margine import M,K,B,START,prev,save
PRIOR=Path('../hf_margine/results')
X=['z_vol','abs_vol','rho','vh_l','ls','weight_h']
Z=['rel_h','rel_l','rel_spread']
EVAL=['hist','base','direct','vol','mix']
SIG=['pari_prob']+['pari_'+a for a in EVAL]
COMBO={'hist':('hist','hist'),'base':('vol','hist'),'vol':('vol','vol'),
       'prob_only':('mix','vol'),'size_only':('vol','mix'),'mix':('mix','mix')}
MODELS=list(COMBO)+['direct','direct_mix','zero','t2']

def load_inputs():
    for line in (PRIOR/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((PRIOR/name).read_bytes()).hexdigest()==digest
    z=prev.panel()
    archive,_=prev.t2(z)
    frozen=pd.read_csv(h.PRIOR/'base_T2.csv.xz',float_precision='round_trip').set_index('row')
    np.testing.assert_array_equal(archive.T2,frozen.loc[archive.row].T2)
    x,fc,_,_=h.predict(archive)
    before=pd.read_csv(PRIOR/'previsioni.csv',parse_dates=['date'],float_precision='round_trip')
    cols=['g','s_vol','s_mix','weight_h','p_hist','p_vol','p_mix']
    u=fc.set_index(K)[cols].sort_index()
    v=before.set_index(K)[cols].sort_index()
    pd.testing.assert_frame_equal(u,v,check_exact=True)
    print('T2 and HF04 fully matched',len(archive),len(v))
    archive.to_pickle('tmp/archive.pkl')
    return x,before[K+['p_hist','p_vol','p_mix']],h.labels(archive)

def add_vars(x):
    x=x.copy()
    x['vh_l']=np.log(x.v_h/x.v_l)
    x['ls']=np.log(x.s_vol)
    x['rel_h']=np.log(x.t_h/x.v_h)
    x['rel_l']=np.log(x.t_l/x.v_l)
    x['rel_spread']=np.log(x.s_mix/x.s_vol)
    assert np.isfinite(x[X+Z]).all().all()
    return x

def estimate(train,test,kind):
    # Counts in a conditional training subset can differ sharply across markets.
    sizes=train.groupby('market').size()
    w=1/(len(sizes)*train.market.map(sizes).to_numpy())
    assert np.isclose(w.sum(),1.)
    def design(d,z):
        return np.column_stack([np.ones(len(d)),d.market.eq('USA'),d.market.eq('EU'),z])
    a,b=prev.standard(train,test,w,X)
    a,b=design(train,a),design(test,b)
    u,v=prev.standard(train,test,w,Z)
    z=np.sqrt(w)[:,None]
    proj=np.linalg.lstsq(a*z,u*z,rcond=1.e-12)[0]
    u,v=u-a@proj,v-b@proj
    y=(train.d/train.s_vol).to_numpy()
    if kind=='L':y=-y
    assert kind=='direct' or min(y)>=0
    def ridge(mat):
        penalty=np.eye(mat.shape[1])*.50
        penalty[0,0]=0
        return np.linalg.solve((mat.T*w)@mat+penalty,(mat.T*w)@y)
    beta=ridge(a)
    both=ridge(np.column_stack([a,u]))
    err=max(np.abs((a.T*w)@u).max(),abs(beta-both[:len(beta)]).max())
    assert err<1.e-10
    p=b@beta
    q=np.column_stack([b,v])@both
    if kind!='direct':
        p=np.maximum(p,0)
        q=np.maximum(q,0)
    local=train.groupby('market').d.mean()
    if kind=='L':local=-local
    stats=dict(kind=kind,latest=train.end.max(),**sizes.reindex(M,fill_value=0).to_dict(),
               fallbacks=3-len(sizes),orth=err,resid_rank=np.linalg.matrix_rank(u,tol=1.e-10))
    coef=pd.DataFrame(dict(kind=kind,field=['intercept','USA','EU']+X+Z,coef=both))
    return test.market.map(local).fillna(local.mean()),p*test.s_vol,q*test.s_vol,stats,coef

def forecast(inputs,old,labels):
    x=add_vars(inputs)
    train=x.merge(labels[K+['end','d']],on=K,validate='1:1')
    now=x.merge(old,on=K,validate='1:1')
    records=[];fits=[];coeff=[]
    for q,g in now[now.date.ge(START)].groupby(now.date.dt.to_period('Q')):
        cut=q.start_time
        t=train[train.end<cut]
        assert h.counts(t).min()>=12 and t.end.max()<cut
        f=g[K+['weight_h','g','s_vol','s_mix','p_hist','p_vol','p_mix']].copy()
        f['tilt']=f.weight_h-.5
        for kind,batch in [('G',t[t.d>=0]),('L',t[t.d<0]),('direct',t)]:
            hist,p,r,j,c=estimate(batch,g,kind)
            fits.append(dict(quarter=str(q),cut=cut,**j))
            coeff.append(c.assign(quarter=str(q)))
            if kind=='direct':
                f['d_direct']=p
                f['d_direct_mix']=r
                ref=hist
            else:
                f[kind+'_hist']=hist
                f[kind+'_vol']=p
                f[kind+'_mix']=r
        for tag,(prob,size) in COMBO.items():
            f['up_'+tag]=f.tilt*(1-f['p_'+prob])*f['G_'+size]
            f['down_'+tag]=f.tilt*f['p_'+prob]*f['L_'+size]
            f['d_'+tag]=(f['up_'+tag]-f['down_'+tag])/f.tilt
        np.testing.assert_allclose(f.d_hist,ref,atol=1.e-12,rtol=0.)
        f['d_zero']=0.
        f['d_t2']=f.g
        for tag in MODELS:f['ev_'+tag]=f.tilt*f['d_'+tag]
        assert f.notna().all().all() and (f.tilt>0).all()
        records.append(f)
    return pd.concat(records,ignore_index=True),pd.DataFrame(fits),pd.concat(coeff,ignore_index=True)

def main():
    dataset=load_inputs()
    pd.to_pickle(dataset,'tmp/sources.pkl')
    fc,j,c=forecast(*dataset)
    assert len(fc)==156 and len(j)==54
    save(fc,'previsioni',False)
    save(j,'fit',False);save(c,'coeff',False)
    print('Min counts per market')
    print(j.groupby('kind')[M].min())
    print('Conditional training sets using market fallback',j.fallbacks.sum())
    print(fc.groupby('market')[['p_mix','G_vol','G_mix','L_vol','L_mix','ev_vol','ev_mix']].mean())
    print('Unpriced changes by market')
    print(fc.groupby('market')[['ev_'+a for a in EVAL]].agg(lambda v:(v<0).sum()))
if __name__=='__main__':main()
