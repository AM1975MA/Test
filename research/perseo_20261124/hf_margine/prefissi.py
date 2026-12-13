"""Refit after removing all later dates, and after perturbing prices and labels unavailable at cutoff."""
from concurrent.futures import ProcessPoolExecutor
from margine import *

def compare(cut):
    saved=pd.read_pickle('tmp/forecast.pkl')
    archive=pd.read_pickle('tmp/archive.pkl')
    z=pd.read_pickle('tmp/inputs.pkl')
    keys=['high_row','low_row','last','joint_n','rho','s_vol','s_mix','g']
    tests=[]
    for mode in ('prefix','shock'):
        changed=z[z.date.le(cut) if mode=='prefix' else z.date.dt.to_period('Q').le(cut.to_period('Q'))].copy()
        late=changed.end.ge(cut)|changed.end.isna()
        if mode=='prefix':
            changed.loc[late,['y','nav_base','abs_y']]=np.nan
            changed.loc[late,'end']=pd.NaT
            changed.loc[late,'valid']=False
        else:
            changed.loc[late,'y']=1.23+changed.loc[late,'row']*.001
            for name in prev.TECH+['width']+prev.stima.X:
                changed.loc[changed.date.gt(cut),name]=changed.loc[changed.date.gt(cut),'row']+1000.
        trial,_=prev.t2(changed)
        x,d,_,_=predict(trial,cut,mode=='shock')
        past=archive[archive.date.le(cut)].set_index('row').sort_index().T2
        rep=trial[trial.date.le(cut)].set_index('row').sort_index().T2
        assert past.index.equals(rep.index)
        tests.append(dict(cut=cut,test=mode,task='T2',n=len(rep),err=(past-rep).abs().max()))
        for task,original,repeated in [('scale',pd.read_csv('results/margini.csv',parse_dates=['date','last'],float_precision='round_trip')[K+keys],x[K+keys]),
                                       ('risk',saved,d)]:
            if task=='risk' and cut<START:continue
            u,v=[f[f.date<=cut].set_index(K).sort_index() for f in (original,repeated)]
            assert u.index.equals(v.index) and u['last'].equals(v['last'])
            if task=='risk':assert u[SIG].equals(v[SIG])
            vals=u.select_dtypes(include=['number','bool']).columns
            e=abs(u[vals].to_numpy(dtype=float)-v[vals].to_numpy(dtype=float))
            tests.append(dict(cut=cut,test=mode,task=task,n=len(u),err=e.max()))
    return tests

if __name__=='__main__':
    dates=pd.read_csv('results/segnali.csv',parse_dates=['date'])
    cuts=sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30'),START]+
               list(dates.groupby(dates.date.dt.year).date.min())))
    with ProcessPoolExecutor(4) as pool:
        report=pd.DataFrame(sum(pool.map(compare,cuts),[]))
    assert report.err.max()<1.e-11
    save(report,'prefissi',False)
    print('Prefix checks',len(report),'maximum',report.err.max())
