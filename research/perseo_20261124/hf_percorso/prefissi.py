"""Price and outcome availability tests, including forecast and feature equality on past dates."""
from percorso import *

def main():
    z=pd.read_pickle('tmp/studio.pkl')
    fc=pd.read_pickle('tmp/titoli.pkl').set_index('row')
    cols=ARMS+[c for c in fc if c.startswith('L_') or c in ROUTES and c not in ARMS]
    out=[]
    for cut in sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30')]+
                     list(fc.groupby(fc.date.dt.year).date.min()))):
        for shock in [False,True]:
            d=(z if shock else z.loc[z.date<=cut]).copy().reset_index(drop=True)
            test=d.loc[d.date<=cut].copy().reset_index(drop=True)
            arr,last=source(test,cut,shock=shock)
            features(test,arr)
            ref=d.loc[d.date<=cut].copy()
            np.testing.assert_array_equal(ref['last'],last)
            err=np.max(abs(test[PER+EXT+['quality']].to_numpy()-ref[PER+EXT+['quality']].to_numpy()))
            assert err==0
            d.loc[d.end.ge(cut),'y']=17. if shock else np.nan
            if shock:d.loc[d.date>cut,FEATURES]=19.
            f,j=forecast(d)
            f=f[f.date<=cut].set_index('row')
            prior=fc.loc[fc.date<=cut]
            assert f.index.equals(prior.index)
            delta=np.max(abs(f[cols].values-prior[cols].values))
            assert delta<1.e-11 and f.latest.equals(prior.latest)
            out.append(dict(cut=cut,test='shock' if shock else 'prefix',n=len(f),features=err,prediction=delta))
    save(pd.DataFrame(out),'cronologia',False)
if __name__=='__main__':main()
