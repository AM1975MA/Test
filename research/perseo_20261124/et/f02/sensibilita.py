"""F02. Stress dei confronti sui singoli layer di gestione, con le stesse scelte del caso centrale."""
import sintesi2 as z
from comune import *
import conto_f02 as c
def task(pair):
    g,m=pair
    a=leggi(g,m);mo=a['mo'];end=mo[-1];days=pd.DatetimeIndex(a['days'])
    with np.load(Q/f'seg_{g}_{m}.npz') as ar:data=dict(ar)
    with np.load(P.parent/f'W31/privato/distanze/{g}_I.npz') as dist:c.conto.carica(m)['dist']=dist[m]
    plans={}
    for h in (0,6):
        base0=tuple(data[k][h] for k in ('ids','w','mode','br','cap','shock'))
        for i in range(16):
            plans[48*h+i]=c.settings(base0,i,slice(0))
    n=a['nomi_operativi'].tolist()
    # I confronti W, E, S, D usano la coppia disponibile. Gli altri rami della griglia sono esclusi.
    central=c.specs(c.scores(a['grid'],mo,days))
    shr=c.specs(c.scores(a['grid'],mo,days,1))
    records=[]
    for k in n:
        if k.count('_')!=1:continue
        j=n.index(k);np.testing.assert_equal(central[k],a['pick'][j])
        for sc,tag,choice in [('cap_rit','centrale',central),('vol10','vol10',central),('vol1','vol1',central),('cap_rit','mesi_tolti',shr)]:
            plan=c.construct(plans,choice[k],mo)
            v,f,b,e=c.mot.run(m,plan,0,end,sc,np.zeros(end+1,bool))
            assert data['keep'][f['id']].all() and e<1.e-7
            if tag=='centrale':
                np.testing.assert_equal(v,a['operativi'][j])
                np.testing.assert_equal(f,a['orders'][a['lim'][j]:a['lim'][j+1]])
            records.append([m,g,'tutto',tag,k,*metric(v[None],days)[0],len(f),f['fee'].sum()])
    print(m,g,len(records),flush=True)
    return records
if __name__=='__main__':
    c.mot.s.setup_market()
    x=pd.DataFrame(sum(parallel(task,U),[]),columns='area gruppo periodo scenario metodo CAGR maxDD Calmar Sortino ordini costi'.split())
    prv('diagnosi_layer',x)
    u=z.compare(x)
    save('stress_layer',u)
    save('gestione_cataloghi',x[x.gruppo=='FULL'])
