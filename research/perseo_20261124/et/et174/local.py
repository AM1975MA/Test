"""Punteggi post-congelamento ET174 A–C. Ogni mese ha lo stesso peso."""
import numpy as np,pandas as pd
from freeze import M,K,G,rd,save,D,dec,source,carica,actual
def make():
    universe=source()
    z=rd(D/'forecasts.csv.gz');P=rd(D/'plans.csv').set_index(['m','date'])
    history=rd('et130/Perseo_ET130_layer.csv',sep=';',decimal=',')
    rows=[];bydec=[];pairs=[];cov=[];individual=[]
    for m in M:
        d=carica(m)
        for dt,t in universe[(universe.market==m)&(universe.date>='2024-01')].groupby('date'):
            g=z[(z.market==m)&(z.date==dt)].copy()
            assert np.array_equal(g.ticker,t.ticker[t.ok])
            ok=t.complete.all()
            if ok:y,r=actual(t,d)
            else:y=r=np.full(len(g),np.nan)
            valid=np.isfinite(y);dn=y<=-.05;ext=(np.abs(y)>=.05)*1.
            base=dict(m=m,date=dt,month=dt[:7])
            cov.append(dict(**base,complete=ok,catalog=len(t),forecasts=len(g),valid=valid.sum(),down=dn.sum(),
                         holders_valid=valid[g.f7].sum()))
            g['y']=y;g['ret']=r
            j=P.loc[m,dt];h=g[g.f7].set_index('ticker')
            assert set(h.index)=={j.fav,j.mate}
            f=h.loc[j.fav];b=h.loc[j.mate];spread=f.ret-b.ret
            hit=.5+.5*np.sign(spread)
            pair=dict(**base,fav=j.fav,mate=j.mate,complete=ok,valid=np.isfinite(spread),
                      spread=spread,rf=f.ret,rb=b.ret,hit=hit,w=j.w_fav,conflict=j.x22)
            for ij in G:
                switch=j['x'+ij]
                pair['hit'+ij]=1-hit if switch else hit
                pair['tilt'+ij]=-(j.w_fav-.5)*spread*.5*switch
            pairs.append(pair)
            if not ok:continue
            def emit(task,grp,sel,losses):
                if not sel.any():return
                vals=[x[sel].mean() for x in losses]
                assert np.isfinite(vals).all()
                rows.append(dict(**base,task=task,group=grp,n=sel.sum(),raw=vals[0],old=vals[1],new=vals[2]))
            if np.isfinite(spread):
                rows.append(dict(**base,task='C',group='all',n=1,raw=hit,old=.5,new=pair['hit22']))
            A=g[['A0','A1','A2']].to_numpy().T;S=g[['S0','S1','S2']].to_numpy().T
            negprob=A*(1-g.sign.to_numpy())
            tail=-y*dn
            allD=negprob*S
            for grp,mask in [('all',valid),('F7',valid&g.f7.to_numpy()),('rep',valid&g.rep.to_numpy())]:
                emit('A',grp,mask,(A-ext)**2)
                emit('B',grp,mask&dn,((S+y)*100)**2)
                emit('Dtail',grp,mask,((allD-tail)*100)**2)
                emit('N',grp,mask,(negprob-dn)**2)
            for k,pr in enumerate(A):
                for band in np.unique(dec(pr[valid])):
                    sel=valid&(dec(pr)==band)
                    bydec.append(dict(**base,version=k,decile=band,n=sel.sum(),pred=pr[sel].mean(),rate=ext[sel].mean()))
            individual.append(g[K+['f7','y','ret']].copy())
        del d
    L=pd.DataFrame(rows);R=pd.DataFrame(pairs);V=pd.DataFrame(cov)
    values=L.groupby(['m','task','group'],as_index=False).agg(months=('date','size'),n=('n','sum'),raw=('raw','mean'),old=('old','mean'),new=('new','mean'))
    for t in values.itertuples():
        if t.task=='A' and t.group=='all':
            ref=history[(history.layer=='L03')&(history.paniere==t.m)].iloc[0]
            assert abs(t.raw-ref.riferimento)<1e-8 and abs(t.old-ref.nuovo)<1e-8 and t.n==ref.numero
    assert V.valid.sum()==52270 and len(R)==102
    save(V,'coverage.csv');save(L,'scores.csv');save(values,'local.csv');save(R,'pairs.csv')
    save(pd.DataFrame(bydec),'cal_month.csv');save(pd.concat(individual,ignore_index=True),'realized.csv.gz')
    print(values[values.group=='all'].round(6).to_string(index=False))
    h=R[R.valid& R.conflict.eq(1)]
    print(h.groupby('m').agg(n=('spread','size'),won=('hit','sum'),spread=('spread','mean'),cost=('tilt22','sum')))
if __name__=='__main__':make()
