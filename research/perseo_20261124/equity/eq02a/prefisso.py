import sys
sys.path.insert(0,"stock")
from ranking import *
def verify():
    with np.load(DEST/'prezzi.npz') as data, np.load('tmp/prices_USA.npz') as bm:
        dates=pd.DatetimeIndex(data['dates'])
        names=pd.Index(data['tickers'])
        sector=data['sector']
        js=pd.DatetimeIndex(bm['dates']).get_indexer(dates)
        b=pd.Index(bm['tickers']).get_loc('SPY')
        assert js.min()>=0 and 'SPY' not in names
        extend=lambda key:np.column_stack([data[key],bm[key][js,b]])
        arrays=(extend('O'),data['H'],data['L'],extend('C'),data['volume'])
    results=dict(np.load(DEST/'rank.npz'))
    for cut in ['2026-01-05','2026-10-02']:
        print(cut,flush=True)
        t=dates.get_loc(cut)+1
        assert t-1 in results['ix']
        arrays2=[a[:t].copy() for a in arrays]
        for a in arrays2:
            a[-1]*=np.random.default_rng(203).uniform(.55,1.55,size=a.shape[1])
        prefix,_,_=build(dates[:t],names,sector,*arrays2)
        compare(results,prefix,t)

verify()
