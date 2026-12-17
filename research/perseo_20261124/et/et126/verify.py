from build import *
import sys,scipy,platform,gzip
def pack():
    for k in ['bands','monthly','results']:
        f=out/(k+'.csv')
        (out/(k+'.csv.gz')).write_bytes(gzip.compress(f.read_bytes(),mtime=0))
def verify():
    d=rd(out/'table.csv')
    g=d[d['sample']=='comune']
    assert len(g)==223 and g.task.nunique()==46
    assert np.allclose(g[['rank_USA','rank_EU','rank_TR']].mean(axis=1),g.avg)
    assert not g.duplicated(['task','model']).any()
    assert g.groupby('task').position.min().eq(1).all()
    for task in ('Ampiezza catalogo','Intervallo catalogo'):
        b=rd(out/'bands.csv').query('task==@task')
        assert len(b)==9 and ((b.lo>0).all() or (b.hi<0).all())
    a=rd(out/'monthly.csv')
    for k,sub in [('Rialzi titolari','ET99'),('Ampiezza catalogo','ET90 volatilità')]:
        u=a[(a.task==k)&(a.model==sub)].set_index(['market','month']).value
        if k.startswith('Rialzi'):
            v=rd('et99/out/scored_held.csv').query('scored').groupby(['market','month']).cal_bu.mean()
        else:
            w=rd('et122/out/local.csv').query("scope=='all'")
            v=w.assign(month=w.date.str[:7]).set_index(['market','month']).amp
        np.testing.assert_allclose(u.sort_index(),v.sort_index(),atol=1.e-10,rtol=0.)
    assert rd('et126/costi/timing.csv').query("sample=='appaiato'").actions.sum()==306
    print('Checks passed',len(g),g.task.nunique(),len(a))
if __name__=='__main__':verify();pack()
