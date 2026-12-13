"""Chronological invariance of the new severity fits and signals with frozen, audited HF04 forecasts."""
from valore import *
from preventivo import decisions,read_fc
def main():
    x,old,y=pd.read_pickle('tmp/sources.pkl')
    pred=read_fc()
    prices=pd.read_csv('results/preventivi.csv',parse_dates=['date'],float_precision='round_trip')
    ref=decisions(pred,prices)
    first=pd.read_csv('results/segnali.csv',parse_dates=['date'])
    cuts=sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30'),START]+
                  list(first.groupby(first.date.dt.year).date.min())))
    results=[]
    for cut in cuts:
        for mode in ('prefix','shock'):
            if cut<START:
                assert not first.loc[first.date<=cut,SIG].any().any()
                results.append(dict(cut=cut,test=mode,n=0,err=0.))
                continue
            if mode=='prefix':
                a=x[x.date<=cut];p=old[old.date<=cut];out=y[y.end<cut];q=prices[prices.date<=cut]
            else:
                lim=cut.to_period('Q').end_time
                a=x[x.date<=lim].copy();p=old[old.date<=lim].copy()
                out=y.copy();q=prices.copy()
                out.loc[out.end.ge(cut),'d']=-10.
                a.loc[a.date>cut,['g','z_vol','abs_vol','s_mix','s_vol','t_h','t_l']]=10.
                p.loc[p.date>cut,['p_vol','p_mix']]=.9999
                q.loc[q.date>cut,'cost']=1.
            z,_,_=forecast(a,p,out)
            alt=decisions(z,q)
            before,after=[d[d.date<=cut].set_index(K).sort_index() for d in (ref,alt)]
            assert after.index.equals(before.index) and before[SIG].equals(after[SIG])
            values=[c for c in pred if c not in K]+['benefit_'+a for a in EVAL]
            v,w=[d[values].to_numpy(dtype=float) for d in (before,after)]
            np.testing.assert_allclose(v,w,atol=1.e-11,rtol=0.,equal_nan=True)
            results.append(dict(cut=cut,test=mode,n=len(after),err=np.nanmax(abs(v-w))))
    r=pd.DataFrame(results)
    save(r,'prefissi',False)
    print('Chronology',len(r),'max',r.err.max())
if __name__=='__main__':main()
