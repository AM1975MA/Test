"""ET27B, sola lettura dei confronti congelati."""
from base import *
a0=pd.read_csv(RES/'sintesi.csv')
ranking=pd.read_csv(RES/'ranking.csv')
out=[];icout=[]
periods={'totale':np.arange(58),'2022-23':np.arange(24),'2024-26':np.arange(24,58)}
for year in range(2022,2027):periods[str(year)]=np.flatnonzero(MO.year==year)
for m in MK:
    with np.load(IN24/f'{m}_pannello.npz') as data:
        ix=np.load(IN24/f'{m}_indici.npy')
        i,j,mo,y=(data[k][ix] for k in ('i','j','mo','r21'))
    for test,pairs in [(26,[('L','P')]),(27,[('X','M'),('Cred','M')])]:
        with np.load(OUT/f'{m}_{test}_21.npz') as raw:
            pred=raw['fo'];take=(raw['nt']>0)&np.isfinite(y)
        frame=pd.DataFrame(dict(i=i[take],mese=mo[take],ticker=j[take],y=y[take]))
        names=models[test-26]
        for c,b in pairs:
            B=pred[take,names.index(b)].astype(float);C=pred[take,names.index(c)].astype(float)
            # Calcolo del rango giornaliero con pandas e media mensile.
            tmp=frame[['i','mese','y']].assign(B=B[:,1],C=C[:,1])
            r=tmp.groupby('i')[['y','B','C']].rank()
            r-=r.groupby(tmp.i).transform('mean')
            num=r[['B','C']].mul(r.y,axis=0).groupby(tmp.i).sum()
            ss=(r*r).groupby(tmp.i).sum()
            corr=num/np.sqrt(ss[['B','C']].mul(ss.y,axis=0))
            corr=corr.loc[tmp.groupby('i').size()>=10]
            bymo=corr.groupby(tmp.groupby('i').mese.first()).mean()
            if c=='X':
                chk=ranking.query('market==@m and h=="21"')
                assert abs((bymo.C-bymo.B).mean()-chk.X_M.iloc[0])<1e-8
            for tag,sl in periods.items():
                v=bymo.loc[sl]
                icout.append([m,test,c,b,tag,v.B.mean(),v.C.mean(),(v.C-v.B).mean()])
            for z,met in enumerate(['Brier','MSE']):
                v=frame.y.to_numpy();target=v if z else v>0
                delta=C[:,z]-B[:,z];e=target-B[:,z]
                g=frame[['mese','ticker']].assign(T=2*delta*e,Q=delta**2,base=e*e)
                tab=g.groupby(['mese','ticker']).mean().groupby(level='mese').mean()
                for tag,sl in periods.items():
                    t,q,s=tab.loc[sl].mean().to_numpy()
                    if tag=='totale':
                        orig=a0.query('market==@m and test==@test and modello==@c and base==@b and metrica==@met and h=="21"')
                        assert len(orig)==1 and abs(orig.gain_pct.iloc[0]-100*(t-q)/s)<1e-8
                    out.append([m,test,c,b,met,tag,t,q,100*t/s,100*q/s,100*(t-q)/s])
save(pd.DataFrame(out,columns='market test modello base metrica periodo T Q T_pct Q_pct gain_pct'.split()),RES/'diagnosi.csv')
save(pd.DataFrame(icout,columns='market test modello base periodo IC_base IC_mod delta'.split()),RES/'diagnosi_ranghi.csv')
