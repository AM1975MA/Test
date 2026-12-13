"""Integrity checks and decision gates. No raw tickers, price panels or model weights exported."""
from percorso import *
from parita import check,read
from publish import manifest

def main():
    check()
    assert len(read('previsioni.csv.xz'))==1869
    assert len(read('caratteristiche.csv.xz'))==2640
    assert read('cronologia.csv')[['prediction','features']].max().max()<1.e-11
    p=read('principale.csv')
    assert len(p)==33 and p.n.eq(51).all()
    bands=read('bande.csv')
    assert len(bands)==396
    assert len(read('conto_bande.csv'))==252
    assert len(read('B_bande.csv'))==90
    for b in ['', 'B_']:
        d=read(b+'conto_riconciliazione.csv')
        assert len(d)==72 and d[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
        assert d.max_positions.max()<=2 and d.min_cash.min()>-1.e-7
        assert len(read(b+'conto_prefissi.csv'))==84
        assert not read(b+'conto_sedute.csv')[['unknown','off_session']].any().any()
    assert read('B_conto_azioni.csv.xz').near.sum()==5
    info=read('confronti.csv')
    rows=[]
    for arm in ['Percorso','Toto','Stabile']:
        for metric in ['mse','hit']:
            z=p[p.metric==metric+'_'+arm]
            j=info[(info.arm==arm)&(info.metric==metric)&info['sample'].isin(['common','own'])]
            assert len(j)==24 and len(z)==3
            np.testing.assert_allclose(z.set_index('market').estimate.sort_index(),
                j.query('sample=="common" and support=="base"').set_index('market').gain.sort_index(),atol=1.e-12)
            tests=dict(positive=(z.estimate>0).all(),stable=(j.gain>0).all(),omit1=(z.omit1>0).all(),
                     supported=(z.lo>0).any() and z.lo.notna().all() and (z.hi>=0).all())
            rows.append(dict(arm=arm,metric=metric,**tests,passes=all(tests.values())))
    criteria=pd.DataFrame(rows)
    criteria['both']=criteria.groupby('arm').passes.transform('all')
    save(criteria,'criteri',False)
    for f in Path('results').glob('*.csv*'):
        fields=pd.read_csv(f,nrows=0).columns
        assert not set(['old','keep','name','price','locked'])&set(fields),f
        for key in set(fields)&{'ticker','proposed','challenger'}:
            assert pd.api.types.is_numeric_dtype(pd.read_csv(f,usecols=[key])[key]),f
    manifest()
if __name__=='__main__':main()
