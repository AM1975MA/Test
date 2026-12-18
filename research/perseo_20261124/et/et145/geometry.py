import os,sys,zipfile,io
sys.path.insert(0,'et144')
from fit import build,markets,pd,np
from assi import assi,stato
def frame():
    f=build()
    with zipfile.ZipFile(os.environ['PERSEO_Q']) as z:
        t,u=[pd.read_csv(z.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
        for m in markets:
            raw=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
            dates=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names']);c=raw['close'].astype(float)
            if m!='USA':
                a=pd.concat([t,u[u.market.eq('TR')]]).query('market==@m')
                i=dates.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
                assert min(i)>=0 and min(j)>=0
                c[i,j]=a.close.values
            v=f[f.market==m]
            ii=dates.get_indexer(pd.to_datetime(v.date))-1;jj=names.get_indexer(v.ticker)
            assert ii.min()>3 and jj.min()>=0
            c=c[:ii.max()+1]
            for start in range(0,c.shape[1],96):
                sel=(jj>=start)&(jj<start+96)
                if not sel.any():continue
                g=assi(c[:,start:start+96])
                idx=ii[sel],jj[sel]-start
                now=[q[idx] for q in g['N']]
                old=[q[idx[0]-3,idx[1]] for q in g['N'][:3]]
                V,S,A,J=now
                angle=np.arctan2(S,V);diff=angle-np.arctan2(old[1],old[0])
                d=dict(V=V,S=S,acc=A,jerk=J,U=g['U'][1][idx],lv=np.log(g['sig'][idx]),sin=np.sin(angle),cos=np.cos(angle),turn=np.sin(diff),persist=np.cos(diff))
                for suffix,eps in [('',0),('z',.15)]:
                    o=stato(V,S,A,eps);p=stato(*old,eps)
                    d['oct'+suffix]=o;d['prev'+suffix]=p;d['step'+suffix]=((p==7)&(o==8)).astype(int)
                f.loc[v.index[sel],list(d)]=np.column_stack(list(d.values()))
    for i in range(1,9):f['o'+str(i)]=(f.oct==i).astype(float)
    assert len(f)==58030 and f.oct.notna().all()
    return f
if __name__=='__main__':
    a=frame()
    print(a.groupby('market')[['oct','lv','V','S','U','acc','jerk']].count())
    a.to_pickle('et145/cache.pkl')
