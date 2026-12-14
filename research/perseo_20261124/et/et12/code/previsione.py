from stima08 import *
import simula06,input08,stima08
def imposta(v,cut='2024-06-14'):
    for mod in (simula06,input08,stima08):
        mod.D=D/v
        mod.CUT=pd.Timestamp(cut)
    context.cache_clear();data.cache_clear()
def train(v):
    imposta(v)
    stima08.FEATS={'pre':PRE}
    pred,ev,train,params=build('main')
    assert (train.last_admission<train.month).all()
    save(train,v+'_stima.csv')
    save(params,v+'_parametri.csv')
    outs=[]
    for m in MARKETS:
        p=pred[m]['pre']
        score=p[:,:,0]-p[:,:,2]
        np.savez_compressed(R/f'{v}_{m}_freno.npz',score=score)
        evm=ev.loc[ev.market.eq(m)&ev.date.ge(BEGIN)].copy()
        evm['score']=score[evm.k,evm.j];outs.append(evm)
    save(pd.concat(outs),v+'_tocchi.csv.gz')
    if v=='D2':
        for stop in ['2024-06-14','2025-06-30']:
            imposta(v,stop)
            small,_,_,_=build('cut')
            for m in MARKETS:
                before=small[m]['pre'];n=len(before);x=pred[m]['pre'][:n]
                np.testing.assert_allclose(x,before,atol=1.e-10,rtol=0,equal_nan=True)
                print(v,stop,m,np.nanmax(abs(x-before)),flush=True)
    print(v,'completo',len(train),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:list(pool.map(train,['storico','D2','severo']))
