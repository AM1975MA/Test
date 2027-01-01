"""Simula ogni piano nella sua interezza. Le varianti con identico calendario condividono il calcolo."""
from segnali import RULE
import conto as C
from conto import np,pd,D,O,save,ME,G,AREAS,S,monthly,stats,perf,tri,recent,isH,ord22,time
def analyse(y,o,mo,base,z):
    r=monthly(y,mo)
    hot=tri&(z>=np.log1p(.1));ordinary=tri&~hot
    hot5=tri&(z>=np.log1p(.05));top=np.flatnonzero(tri)[np.argsort(z[tri])[-3:]]
    def trim(mask):
        j=np.flatnonzero(mask);u=j[np.argsort((r-base)[j])[:-3]]
        return perf(r[u])-perf(base[u])
    a=stats(y,mo,o)
    a.update(n_ord=ordinary.sum(),n_picchi=hot.sum(),n_cinque=hot5.sum(),
      ordinari=perf(r[ordinary]),picchi=perf(r[hot]) if hot.any() else np.nan,
      sopra5=perf(r[hot5]) if hot5.any() else np.nan,top3=perf(r[top]),
      persi=(r[hot]<base[hot]-1e-10).sum(),persi_H=(r[isH]<base[isH]-1e-10).sum(),
      peggior_picco=100*(np.exp(r[hot])-np.exp(base[hot])).min() if hot.any() else np.nan,
      persi_01=(np.exp(r[hot])<np.exp(base[hot])-.001).sum(),sotto10=((r[hot]<np.log1p(.10))&(base[hot]>=np.log1p(.10))).sum(),
      senza3=trim(ordinary),senza3_22=trim(ord22),ord_pos=(r[ordinary]>base[ordinary]+1e-10).sum(),
      ord_neg=(r[ordinary]<base[ordinary]-1e-10).sum(),dd36=100*(y[mo[24]:mo[60]+1]/np.maximum.accumulate(y[mo[24]:mo[60]+1])-1).min(),
      stop=o['stop'].sum(),spese36=o['fee'][(o['day']>=mo[24])&(o['day']<mo[60])].sum())
    for i in range(2,7):a['a'+str(2020+i)]=perf(r[12*i:12*(i+1)])
    return a
def case(g):
    m=C.area;mo=C.mo;run=C.plan(g);base=C.read(D/f'{m}_{g}_base.npz')
    mat=C.read(D/f'{m}_{g}_scelte.npz')['mult']
    z=monthly(base['c1'],mo);rows=[];path={};ordini={}
    for sc in S:
        b=monthly(base[sc],mo)
        cache={mat[0].tobytes():(base[sc],base[sc+'o'],'Z')}
        for r,v in zip(RULE,mat):
            key=v.tobytes()
            if key not in cache:
                y,o=run(sc,v);cache[key]=(y,o,r)
            y,o,k=cache[key]
            if k==r:
                err,mc,_=C.audit.audit(C.E,o,0,y,sc,10000.)
                assert np.array_equal(y[:mo[24]+1],base[sc][:mo[24]+1])
                ordini[sc+'_'+k]=o
            else:err=mc=np.nan
            path[sc+'_'+r]=y
            a=analyse(y,o,mo,b,z)
            rows.append(dict(area=m,gruppo=g,scenario=sc,regola=r,calcolo=k,errore=err,cassa=mc,sedute_ridotte=(v[mo[24]-1:mo[60]-1]<1).sum(),**a))
    np.savez_compressed(D/f'{m}_{g}_nav.npz',**path)
    np.savez_compressed(D/f'{m}_{g}_ordini.npz',**ordini)
    return rows
def main():
    rows=[];start=time.time()
    for m in AREAS:
        C.environment(m)
        rows+=C.pool(case,['FULL'])
        np.savez_compressed(D/f'{m}_date.npz',days=C.E['days'],mo=C.mo)
        print(m,'intero',round(time.time()-start,1),flush=True)
        rows+=C.pool(case,G[1:])
        print(m,len(rows),round(time.time()-start,1),flush=True)
    t=save(rows,'conti',True);assert len(t)==558*len(RULE)
    save(t[t.gruppo=='FULL'],'conti')
    b=save(t[(t.gruppo=='FULL')&(t.scenario=='c1')&~(t.regola=='Comune')],'conti_c1')
    save(t.groupby('area',as_index=False).agg(casi=('regola','size'),distinti=('errore','count'),massimo_errore=('errore','max'),minimo_contante=('cassa','min')),'audit')
    print(b[['area','regola','finale','stallo','triennio','ord22','forti','ordinari','n_picchi','picchi','persi','top3','calo']].round(2).to_string(index=False))
if __name__=='__main__':main()
