"""New simulation for the frozen selection, including the ADV-conditioned test."""
from shared_h import *
from scipy.stats import ttest_1samp
def run():
    assert sha(G/'results/gate01G.json')==sha('../g01/results/gate01G.json') if Path('../g01/results/gate01G.json').exists() else True
    gate=json.loads((G/'results/gate01G.json').read_text())
    assert gate['allow_02'] is False and gate['allow_03'] is False and gate['noise_pass'] and gate['release_checks']==24
    assert all(sha(G/f)==v for f,v in gate['sha256'].items())
    assert all(sha(G/l[66:])==l[:64] for l in (G/'SHA256.txt').read_text().splitlines())
    # Zero-drift random walks. Rank scores and membership precede each open-to-open interval.
    out=[]
    for h in (5,21):
        for seed in range(100):
            rng=np.random.default_rng(np.random.SeedSequence([42,h,seed]))
            n=(1008-2)//h
            prices=np.cumprod(1+rng.normal(0,.01,(1008,64)),axis=0)
            dates=np.arange(n)*h
            adv=rng.uniform(500000,2200000,(n,64))
            signal=rng.normal(size=(n,64))
            fwd=prices[dates+1+h]/prices[dates+1]-1
            r=np.argsort(np.argsort(signal,axis=1),axis=1)-31.5
            v=np.argsort(np.argsort(fwd,axis=1),axis=1)-31.5
            ic=(r*v).sum(1)/(r*r).sum(1)
            mask=adv>=1000000
            assert np.all(mask.sum(1)>=10)
            def top(score):
                k=np.argpartition(score,-10,axis=1)[:,-10:]
                return np.take_along_axis(fwd,k,axis=1).mean(1)
            a=top(signal)
            b=top(np.where(mask,signal,-np.inf))
            out.append([h,seed,ic.mean(),a.mean()/a.std(ddof=1)*np.sqrt(252/h),(a-fwd.mean(1)).mean(),(a-b).mean(),top(fwd).mean()])
            if seed==0:
                x=pd.DataFrame(dict(sid=np.repeat(dates,64),view='test',H=h,mix_resid=signal.ravel(),mom63=signal.ravel(),adv21=adv.ravel(),fwd=fwd.ravel()))
                y=select(x)
                for col,target in [('model',a),('restricted',b)]:
                    np.testing.assert_allclose(y[y[col]].groupby('sid').fwd.mean(),target,atol=1.e-14)
    d=pd.DataFrame(out,columns=['H','seed','ic','sharpe_gross','excess','substitution','oracle'])
    d.to_csv(R/'noise_paths.csv',index=False)
    results=[]
    for h,g in d.groupby('H'):
        assert g.oracle.min()>0
        for k in ['ic','sharpe_gross','excess','substitution']:
            t,p=ttest_1samp(g[k],0)
            results.append([h,k,g[k].mean(),t,p])
    s=pd.DataFrame(results,columns=['H','measure','mean','t','p'])
    s['holm']=holm(s.p)
    s.to_csv(R/'noise.csv',index=False)
    print(s.to_string(index=False))
    assert s.holm.min()>.05
    j={'pass':True,'paths_per_horizon':100,'tests':len(s),'G2':sha(G/'results/gate01G.json'),'source':sha('shared_h.py'),'noise':sha(R/'noise.csv')}
    (R/'preflight.json').write_text(json.dumps(j,indent=2)+'\n')
if __name__=='__main__':run()
