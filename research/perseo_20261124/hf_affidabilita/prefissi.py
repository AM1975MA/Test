"""Truncate inputs and change future outcomes. No re-fitting of the frozen upstream networks."""
from concurrent.futures import ProcessPoolExecutor
from previsioni import *

def check(cut):
    saved=pd.read_pickle('tmp/forecasts.pkl')
    z=pd.read_pickle('tmp/inputs.pkl')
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
            changed.loc[late,'abs_y']=abs(changed.loc[late,'y'])
            changed.loc[late,'nav_base']=1.23
            for name in TECH+["width"]+stima.X: changed.loc[changed.date.gt(cut),name]=changed.loc[changed.date.gt(cut),"row"]+1000.
        trial=run(changed,check=False)
        for task,key,cols in [('forecast',['row'],['T2']),('date',K,None),('line',['row'],None)]:
            if task=="line" and cut<START:continue
            def relevant(data):
                frame=data[task]
                frame=frame.loc[frame.date<=cut].set_index(key).sort_index()
                if cols is not None:return frame[cols]
                return frame.select_dtypes(include=['number','bool'])
            a,b=relevant(saved),relevant(trial)
            assert a.index.equals(b.index)
            if task=='date':
                assert a[SIGNALS].equals(b[SIGNALS])
                b=b.reindex(columns=a.columns)
            x=a.to_numpy(dtype=float)
            y=b.to_numpy(dtype=float)
            assert np.allclose(x,y,atol=1.e-11,rtol=0.,equal_nan=True)
            tests.append(dict(cut=cut,test=mode,task=task,rows=len(x),max_diff=np.nanmax(abs(x-y))))
    return tests
if __name__=='__main__':
    d=pd.read_csv('results/segnali.csv',parse_dates=['date'])
    cuts=sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30'),pd.Timestamp('2022-07-01')]+
                    list(d.groupby(d.date.dt.year).date.min())))
    # Before July 2022 no learned error forecasts exist. Only raw alarms and T2 are checked there.
    with ProcessPoolExecutor(4) as pool:
        tests=pd.DataFrame(sum(pool.map(check,cuts),[]))
    save(tests,'prefissi',False)
    print('Prefix comparisons',len(tests),'maximum',tests.max_diff.max())
