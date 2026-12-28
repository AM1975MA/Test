"""Ricostruzione delle proposte comuni dall'inizio delle date negoziabili."""
from pathlib import Path
import sys
root=Path.cwd()
sys.path.insert(0,str(root/'W29'))
from prepara import *
pd31=root/'W31/privato'
def retro(g):
    pp,pred=select(g)
    q=K.s11(g,pred)
    report=[]
    for m in M:
        z=model.market(m);days=z.days;mo=np.flatnonzero(~days.to_period('M').duplicated())
        keep=U[f'{g}_{m}_B']
        same(keep,np.ones(z.cash,bool) if g=='FULL' else P.allcat.loc[P.allcat.market==m,g].to_numpy(bool))
        hist=pd.read_csv(root/'D2/et12/dati/piani.csv').query("market==@m and date<'2026-11-02'")
        assert (hist.known<hist.date).all() and (hist.prior.fillna('')<hist.date).all()
        same(days.get_indexer(pd.to_datetime(hist.date)),z.ix)
        e=K.ridge(m,pp[m],keep);first=min(e)
        _,bp,*_=AA.estendi(g,m,pp[m],keep,mo)
        p=dict(pp[m],pair=bp)
        lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
        # Esclusione completa della famiglia Ridge senza stima, compreso il suo voto.
        assert not np.any(lib[1][:9,:first])
        admit=np.r_[keep,True,True]
        assert admit[raw[:,9:]].all() and admit[raw[first:]].all()
        assert admit[lib[0]].all()
        w=A.vote(raw)['D'];pre=raw[:first,9:]
        w[:first,:9]=0.;w[:first,9:]=distinct(pre)
        assert np.allclose(w.sum(1),1)
        v=A.finalvote(lib,w,z.cash,C.ensemble(lib,z.cash)[2:])
        # Ricostruzione separata senza la matrice delle prime nove proposte.
        mini=[x[9:,:first] for x in lib];short=A.finalvote(mini,distinct(pre),z.cash,C.ensemble(mini,z.cash)[2:])
        same(v[0][:first],short[0]);same(v[1][:first],short[1])
        # Conservare le regole comuni del motore BP. L'uscita anticipata dello stop
        # al 5,5% prima del 2022 è identica per qualunque voto sul freno.
        full=layers(v,1,0,True)
        bb=banda(full,0)
        data={'mo':mo,'keep':keep,'dates':days.values,'first':first}
        for k,x in zip(A.fields,bb):data['BP_'+k]=x
        assert admit[bb[0]].all()
        with np.load(root/f'W30/privato/seg_{g}_{m}.npz') as prev:
            a=mo[27];b=mo[48]
            same(banda(full,a)[1][a:],prev['BP_w'][a:])
            for k,x in zip(A.fields,bb):
                if k!='w':same(x[first:],prev['BP_'+k][first:])
            base_diff=(prev['BP_ids'][:first]!=bb[0][:first]).any(1)|(abs(prev['BP_w'][:first]-bb[1][:first])>1.e-10).any(1)
            roll=(abs(prev['BP_w'][b:]-bb[1][b:])>1.e-10).any(1)
        np.savez_compressed(pd31/f'seg_{g}_{m}.npz',**data)
        report.append([g,m,keep.sum(),str(days[first].date()),len(e),min(t[1] for t in e.values()),len(q),max(t[-1] for t in q),len(hist),first,base_diff.sum(),roll.sum()])
    print(g,flush=True)
    return report
if __name__=='__main__':
    setup();setup_market();AA.bank={}
    for m in M:
        z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
        hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        AA.bank[m]=[AA.allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
    items=pool(retro) if len(sys.argv)==1 else [retro(x) for x in sys.argv[1:]]
    df=pd.DataFrame(sum(items,[]),columns='gruppo area universo prima_ridge stime_ridge distacco trimestri erroreS11 segnali_H sedute_avvio differenze_avvio differenze24'.split())
    print(df.groupby('area').agg({'differenze_avvio':'sum','differenze24':'sum','prima_ridge':['min','max'],'distacco':'min','erroreS11':'max'}))
    if len(sys.argv)==1:df.to_csv(pd31.parent/'avvio.csv',index=False)
