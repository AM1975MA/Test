from comune import *
def local():
    out=[];audit=[];roles=[];dets=[];hist=[]
    for g,m in U:
        with np.load(Q/f'pred_{g}_{m}.npz') as ar:
            a=ar['audit'];loss=ar['loss'];assert np.isfinite(loss).all()
            assert np.isfinite(ar['scores']).all() and (a[:,5]>=5).all()
            assert np.isfinite(a).all() and (a[:,8:10]<1.e-10).all() and np.array_equal(a[:,1]-a[:,4],a[:,5])
        with np.load(Q/f'seg_{g}_{m}.npz') as ar:
            s=ar['local'];ic=ar['ic'];t=ar['ix'];r=ar['pairs'][:,:,0];d=ar['days'][t];b=ar['log']
            assert np.isnan(s[t+21>=ar['mo'][-1]]).all() and np.isnan(ic[t+21>=ar['mo'][-1]]).all()
            assert np.array_equal(r[:,4,1],r[:,0,1]) and np.array_equal(r[:,5,0],r[:,0,0])
            assert np.array_equal(r[:,6,0],r[:,4,0])
            assert np.array_equal(b[:,0],t) and (b[:,1]<=t-5).all()
            assert (b[:,2:11][b[:,11:]<12]==0).all()
            complete=np.isfinite(s).all((1,2))
            audit.append([m,g,len(a),int(a[:,7].sum()),int(a[:,6].sum()),int(a[:,5].min()),a[:,8].max(),a[:,9].max(),int(a[:,10].sum()),complete.sum(),len(t)-complete.sum(),int((b[:,11]>=12).sum()),*loss.mean(0).ravel()])
            for h,k in enumerate(['PRIMO','SECONDO','DUE_secondo']):
                for node in range(3):
                    valid=b[:,11+h*3+node]>=12;f=b[valid,2+h*3+node]
                    roles.append([m,g,k,node,len(f),*np.bincount(f,minlength=4)])
            for j,k in enumerate(mod):
                for i,dt in enumerate(d):
                    dets.append([m,g,str(dt)[:10],k,*r[i,j],*s[i,j],complete[i],*(ic[i,j] if j<4 else [np.nan]*12)])
                for period,mask in [('tutto',complete),('2020-23',complete&(d<np.datetime64('2024-01-01'))),('2024-26',complete&(d>=np.datetime64('2024-01-01')))]:
                    a1=s[mask,j];a0=s[mask,0];delta=(a1-a0).mean(1)
                    mean=delta.mean();winner=delta.argmax()
                    changed=(r[mask,j]!=r[mask,0]).any(1)
                    gap=(delta.sum()-delta[winner])/(len(delta)-1)
                    removals=[]
                    for ticker in np.unique(r[mask][:,[0,j]]):
                        use=(r[mask][:,[0,j]]!=ticker).all((1,2))
                        if use.sum()>=len(delta)/2:removals.append(delta[use].mean())
                    alt=np.nanmean(ic[mask,j],axis=0) if j<4 else np.full(12,np.nan)
                    out.append([m,g,period,k,mask.sum(),changed.sum(),*alt[:2],*alt[2:],*(100*a1.mean(0)),100*a1.mean(),100*mean,100*gap,100*min(removals),100*max(removals),np.sum(delta>0),np.sum(delta<0)])
    df=pd.DataFrame(out,columns=('area gruppo periodo metodo date cambi IC RankIC '+' '.join(['D'+str(i+1) for i in range(10)])+' primo secondo coppia delta senza_mese_migliore minimo_senza_titolo massimo_senza_titolo meglio peggio').split())
    prv('locale',df);save('ranking',df.query("gruppo=='FULL'"))
    s=df.query("gruppo!='FULL'").copy();s['positivo']=s.delta>0;s['negativo']=s.delta<0
    save('rank_meta',s.groupby(['area','periodo','metodo']).agg(IC=('IC','median'),RankIC=('RankIC','median'),med_delta=('delta','median'),meglio=('positivo','sum'),peggio=('negativo','sum'),med_primo=('primo','median'),med_secondo=('secondo','median')).reset_index())
    a=pd.DataFrame(audit,columns='area gruppo stime ETF_test ETF_densi gap errore_beta errore_score scambi completi esclusi selezione L1 L8 L16 L24 LA1 LA8 LA16 LA24'.split());save('replica',a)
    b=pd.DataFrame(roles,columns='area gruppo ruolo voto date R RA L LA'.split());save('ruoli',b)
    c=pd.DataFrame(dets,columns='area gruppo data metodo id1 id2 r1 r2 comune IC RankIC D1 D2 D3 D4 D5 D6 D7 D8 D9 D10'.split());prv('punti',c)
    print(a.sum(numeric_only=True))
    print(df.query("gruppo=='FULL' and periodo=='tutto'")[['area','metodo','date','RankIC','primo','secondo','coppia','delta','senza_mese_migliore','minimo_senza_titolo','massimo_senza_titolo']].round(3).to_string(index=False))
if __name__=='__main__':local()
