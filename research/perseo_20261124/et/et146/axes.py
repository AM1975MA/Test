import sys
sys.path.insert(0,'et145')
from geometry import *
def frame():
    f=build()
    with zipfile.ZipFile(os.environ['PERSEO_Q']) as z:
        t,octdata=[pd.read_csv(z.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
        for m in markets:
            raw=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
            dates=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names']);c=raw['close'].astype(float)
            if m!='USA':
                a=pd.concat([t,octdata[octdata.market.eq('TR')]]).query('market==@m')
                i=dates.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
                assert min(i)>=0 and min(j)>=0
                c[i,j]=a.close.values
            v=f[f.market==m]
            ii=dates.get_indexer(pd.to_datetime(v.date))-1;jj=names.get_indexer(v.ticker)
            assert ii.min()>6 and jj.min()>=0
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
                x,y=old[:2];u,w=[q[idx[0]-6,idx[1]] for q in g['N'][:2]]
                def angular(x,y,a,b):
                    return np.where(np.hypot(x,y)*np.hypot(a,b)>1e-12,np.arctan2(x*b-y*a,x*a+y*b)/3,np.nan)
                om=angular(x,y,V,S)
                den=np.hypot(x-u,y-w)*np.hypot(V-x,S-y)*np.hypot(V-u,S-w)
                cur=np.divide(2*((x-u)*(S-y)-(y-w)*(V-x)),den,out=np.full_like(V,np.nan),where=den>1e-12)
                d.update(omega=om,alpha=(om-angular(u,w,x,y))/3,curve=cur,radial=(np.hypot(V,S)-np.hypot(x,y))/3)
                for suffix,eps in [('',0),('z',.15)]:
                    o=stato(V,S,A,eps);p=stato(*old,eps)
                    d['oct'+suffix]=o;d['prev'+suffix]=p;d['step'+suffix]=((p==7)&(o==8)).astype(int)
                f.loc[v.index[sel],list(d)]=np.column_stack(list(d.values()))
    for i in range(1,9):f['o'+str(i)]=(f.oct==i).astype(float)
    assert len(f)==58030 and f.oct.notna().all()
    return f
if __name__=='__main__':
    a=frame()
    assert a.groupby(['market','ticker']).family_id.nunique().max()==1
    print(a[['omega','alpha','curve','radial']].count())
    a.to_pickle('et146/cache.pkl')
