"""Prefix checks on frozen T00 ranks and frozen HF01 predictions."""
from fit02 import *

def check():
    z=pd.read_pickle('tmp/panel.pkl')
    f=pd.read_pickle('tmp/pred.pkl')
    dates=sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30')]+[g.date.min() for _,g in z[z.date>=B].groupby(z.date.dt.year)]))
    rows=[]
    for cut in dates:
        truncated=z[z.date<=cut].copy()
        frozen=truncated.copy()
        flag=frozen.end.ge(cut)|frozen.end.isna()
        # A known end before a cut within a quarter still cannot enter a fit for that quarter.
        frozen.loc[flag,['valid']]=False
        frozen.loc[flag,['y','nav_base','abs_y','loss']]=np.nan
        frozen.loc[flag,'end']=pd.NaT
        shocked=z.copy()
        future=shocked.end.ge(cut)
        shocked.loc[future,['y','nav_base','abs_y','loss']]=[1.23,1.23,1.23,0.]
        shocked.loc[shocked.date>cut,TECH+SIGNALS]=1000.
        for test,df in [('truncated',frozen),('shocked',shocked.loc[shocked.date.dt.to_period('Q')<=cut.to_period('Q')])]:
            # Remove dates after the decision under test from the comparison, never from the panel for shock.
            trial,_=forecast(df)
            for k,sub in trial.items():
                key=['row'] if 'row' in sub else K
                valid=truncated[key].drop_duplicates()
                ref=f[k].merge(valid,on=key,validate='1:1').set_index(key).sort_index()
                comp=sub.merge(valid,on=key,validate='1:1').set_index(key).sort_index()
                assert ref.index.equals(comp.index)
                err=float((ref-comp).abs().max().max())
                assert err<1e-12
                rows.append(dict(cut=cut,test=test,task=k,n=len(ref),max_error=err))
    save(pd.DataFrame(rows),'prefissi_stime',False)
    print(len(rows),'prefix tests',max(r['max_error'] for r in rows))
if __name__=='__main__':check()
