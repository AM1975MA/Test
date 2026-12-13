"""Reconcile HF04 and HF04B from the published tables, then generate checksums."""
from margine import M, K, SIG, np, pd, save, PRIOR
from publish import manifest
from pathlib import Path
import hashlib

def f(name,ext=''):
    return pd.read_csv('results/'+name+'.csv'+ext,float_precision='round_trip')

def test():
    for line in (PRIOR/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((PRIOR/name).read_bytes()).hexdigest()==digest
    x=f('previsioni')
    assert len(x)==156 and not x.duplicated(K).any() and (x['last']<x.date).all()
    assert x.joint_n.eq(64).all() and not x.fallback.any()
    fit=f('fit')
    assert len(fit)==18 and fit[M].min().min()>=12 and (fit.latest<fit.cut).all() and fit.orth.max()<1.e-10
    assert len(f('parita'))==36 and f('parita').max_nav.max()<1.e-7
    assert len(f('prefissi'))==46 and f('prefissi').err.max()<1.e-11
    s=f('segnali')
    assert len(s)==174 and not s.duplicated(K).any() and not s.loc[s.date<'2022-07',SIG].any().any()
    assert s.pari_mix.equals(s.pari_vol) and s.pari_vmix.equals(s.pari_vvol)
    assert s[SIG].sum().sum()==len(f('conto_omissioni'))==237 and f('conto_marginali').empty
    assert len(f('conto_replica_HF03'))==27 and f('conto_replica_HF03').identical.all()
    a=f('conto_parita_rete')
    assert len(a)==24 and a.filter(like='_equal').all().all() and a.max_nav_delta.max()==0
    assert len(f('conto_parita'))==24 and f('conto_parita').nav_error.max()<1.e-7
    for prefix,n,pref,nav,orders,contrasts in [('conto_',96,126,166464,49090,51),('B_',60,72,104040,30952,27)]:
        d=f(prefix+'riconciliazione')
        assert len(d)==n and d.max_positions.max()<=2 and d[['max_nav','max_cash','max_native','max_quantity']].abs().max().max()<1.e-7
        assert len(f(prefix+'prefissi'))==pref and f(prefix+'prefissi').error.max()<1.e-7
        for kind,num in [('nav',nav),('eseguiti',orders)]:
            assert sum(len(f(prefix+kind+'_'+m,'.xz')) for m in M)==num
        c=f(prefix+'confronti')
        assert len(c)==contrasts and c.n.eq(58).all()
    b=f('B_pesi')
    active=f('conto_segnali').query('arm=="pari_mix"')[K+['two_leg']]
    b=b.merge(active,on=K,validate='1:1')
    assert len(b)==156 and b.eligible.equals(b.two_leg)
    assert b.groupby('market').eligible.sum().eq(51).all()
    for arm in ['hist','vol','mix']:
        target=np.where(b.eligible,b.weight_h-(b.weight_h-.5)*b['p_'+arm],b.native)
        np.testing.assert_allclose(b[arm],target,atol=1.e-12,rtol=0.)
    assert not f('conto_criteri').pass_all.any() and not f('criteri').passes.any()
    p=f('principale')
    assert len(p)==36 and p.n.eq(45).all()
    e=f('esiti','.gz').query('support=="base" and common')
    assert len(e)==135 and e.groupby('month').size().eq(3).all()
    for t in p.itertuples():
        d=e[e.market==t.market]
        a=d[t.metric+'_'+t.arm]
        c=d[t.metric+'_'+t.ref]
        np.testing.assert_allclose([t.loss,t.control,t.pct],[a.mean(),c.mean(),100*(c.sum()-a.sum())/c.sum()],atol=1.e-11,rtol=0.)
    # Decompose the gross tilt into frequency and size. This is a descriptive identity, not a new strategy.
    rows=[]
    for (m,alarm),d in e.groupby(['market','pari_mix']):
        up=d.tilt[d.tilt>0]
        dn=d.tilt[d.tilt<0]
        assert len(up)+len(dn)==len(d) and len(dn)==d.bad.sum()
        rows.append(dict(market=m,alert=alarm,n=len(d),wrong=len(dn),right=len(up),positive=up.mean(),
              negative=dn.mean(),gain=up.sum(),loss=dn.sum(),mean=d.tilt.mean(),total=d.tilt.sum()))
    save(pd.DataFrame(rows),'sovrappeso',False)
    print('HF04 and HF04B checks passed')

if __name__=='__main__':
    test()
    manifest()
