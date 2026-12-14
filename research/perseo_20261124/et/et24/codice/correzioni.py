"""Verifica ET24B, eseguita dopo il blocco dei risultati principali."""
from valuta import *
def main():
    agg=[];allx=[];single=[];ind=[];changes=[]
    for m in MK:
        a=carica(m);d,names,cl,op=dati(m)
        ix=np.load(OUT/f'{m}_indici.npy')
        mo=a['mo'][ix];j=a['j'][ix];i=a['i'][ix];n=len(names)
        for mode in ['singolo','comune']:
            pred=np.load(OUT/f'{m}_21.npz')[mode]
            for horizon in ['21','M']:
                y=a['r'+horizon][ix]
                take=np.isfinite(y+pred[:,0,0])
                truth=targets(y[take])
                idx=j[take]*T+mo[take]
                def avg(x,mask=None):
                    loc=idx if mask is None else idx[mask]
                    den=np.bincount(loc,minlength=n*T)
                    return (np.bincount(loc,weights=x if mask is None else x[mask],minlength=n*T)/np.where(den>0,den,np.nan)).reshape(n,T)
                def glob(x):return np.nanmean(x,axis=0)
                for k,co in enumerate(['CB','PB','TO']):
                    p=pred[take,MODELS.index(co[0])].astype(float)
                    b=pred[take,MODELS.index(co[1])].astype(float)
                    diff=p-b
                    flip=(p[:,0]>.5)!=(b[:,0]>.5)
                    better=(p[:,0]>.5)==truth[:,0]
                    changes.append([m,mode,horizon,co,len(flip),flip.sum(),(flip&better).sum(),np.nanmean(glob(avg(better*1.,flip)))])
                    for r,metric in enumerate(O[:3]):
                        if r==2 and (co!='PB' or mode!='comune'):continue
                        v=avg((2*diff*(truth-b))[:,r])
                        w=avg(diff[:,r]**2)
                        gain=avg(((truth-b)**2-(truth-p)**2)[:,r])
                        np.testing.assert_allclose(v-w,gain,rtol=1.e-7,atol=1.e-14)
                        focus=glob(v) if r<2 else glob(gain)
                        rec=dict(market=m,modo=mode,h=horizon,contrasto=co,metrica=metric,termine=np.nanmean(glob(v)),
                            costo=np.nanmean(glob(w)),delta=np.nanmean(glob(gain)),test='termine' if r<2 else 'delta',
                            prima=np.nanmean(focus[:24]),dopo=np.nanmean(focus[24:]))
                        if horizon=='21':
                            allx.append(focus);agg.append(rec)
                            if mode=='singolo':
                                e=pd.DataFrame(dict(market=m,ticker=names,contrasto=co,metrica=metric,mesi=np.isfinite(v).sum(1),
                                    termine=np.nanmean(v,axis=1),costo=np.nanmean(w,axis=1),prima=np.nanmean(v[:,:24],axis=1),
                                    dopo=np.nanmean(v[:,24:],axis=1)))
                                single.append(e);ind.append(v)
                        else:
                            last=[l for l in agg if all(l[q]==rec[q] for q in ['market','modo','contrasto','metrica'])]
                            assert len(last)==1
                            last[0]['M']=np.nanmean(focus)
    for table,values,path in [(pd.DataFrame(agg),np.stack(allx),'B_mercati.csv'),
                (pd.concat(single,ignore_index=True),np.vstack(ind),'B_serie.csv.gz')]:
        keep=np.isfinite(values).sum(1)>=36
        obs,se,c=conf(values[keep],6)
        table.loc[keep,'lo']=obs-c*se;table.loc[keep,'hi']=obs+c*se;table['cut']=c
        print(path,sum(keep),c,sum(table.lo>0))
        salva(table,path)
    salva(pd.DataFrame(changes,columns=['market','modo','h','contrasto','n','cambi','corretti','quota_ponderata']),'B_cambi.csv')
if __name__=='__main__':main()
