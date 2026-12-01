"""Regression cases for archive opening independence and data-only destinations."""
import numpy as np
import pandas as pd
from quotes import convert_bars
from selection import opportunity, unique_best
from verifica_fonti import preopen_universe


def check():
    dates=pd.bdate_range('2020-01-01',periods=90)
    tape=pd.DataFrame({'open':100.,'low':98.,'close':101.,'adj_close':101.,'volume':1},index=dates)
    reference=convert_bars(tape,1.)
    changed=tape.copy()
    changed.loc[dates[-1],['close','adj_close','volume','low']]=[0.,np.nan,0.,np.nan]
    assert convert_bars(changed,1.).O.iloc[-1]==reference.O.iloc[-1]
    rng=np.random.default_rng(42)
    hist=pd.DataFrame(100*np.exp(np.cumsum(rng.normal(0,.01,(90,4)),axis=0)),index=dates,columns=list('ABCD'))
    table=pd.DataFrame({'score':[.8,.7,.6,.5],'eligible':True,'trend':.1},index=hist.columns)
    assert opportunity(hist,table,['A','B'])[0]=='C'
    table.at['D','score']=.65
    assert opportunity(hist,table,['A','B'])[0]=='D'
    names={'A':'q','B':'z','C':'p','D':'w'}
    assert opportunity(hist.rename(columns=names),table.rename(index=names),['q','z'])[0]=='w'
    table.loc[['C','D'],'trend']=-.1
    assert opportunity(hist,table,['A','B'])[0] is None
    assert unique_best(pd.Series([.6,.6])) is None
    time='2025-01-05T20:00:00Z';opening='2025-01-06T08:00:00Z'
    f=pd.DataFrame({'ticker':['A','B','C','A'],'buyable':[True,True,True,False],
        'published_at':['2025-01-01','2025-01-07','2024-01-01','2025-01-08'],
        'effective_from':['2025-01-01','2025-01-01','2024-01-01','2025-01-01'],
        'effective_until':[None,None,'2025-01-02',None]})
    assert preopen_universe(list('ABCD'),f,time,opening).to_dict()==dict(A=True,B=False,C=False,D=False)
    assert not preopen_universe(list('ABCD'),f.iloc[:0],time,opening).any()
    expired=f.iloc[[0,0]].copy()
    expired.iloc[1,expired.columns.get_loc('published_at')]='2025-01-02'
    expired.iloc[1,expired.columns.get_loc('effective_until')]='2025-01-04'
    assert not preopen_universe(['A'],expired,time,opening).any()
    print('Opening invariance, score change, name permutation, cash, ties and effective-date receipts passed.')


if __name__=='__main__':
    check()
