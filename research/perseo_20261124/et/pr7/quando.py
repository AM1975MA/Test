"""Scomposizione logaritmica esatta fra completo e ciascuna metà, poi media."""
from pathlib import Path
import numpy as np,pandas as pd
OUT=Path('pr7/out');PV=Path('priv7');(PV/'tc').mkdir(exist_ok=True,parents=True)
G=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
def save(rows,k,priv=False):
    pd.DataFrame(rows).to_csv((PV if priv else OUT)/(k+'.csv'),index=False,float_format='%.12g')
def run():
    old=np.load('priv6/calcolo.npz')
    dat=pd.read_csv('priv6/mesi.csv');ref=pd.read_csv('priv6/conti.csv')
    rows=[];times=[];groups=[];omit=[];pairs=[];sensitivity=[]
    for d in [2,1,0]:
        for model in ['G6B','RQK']:
            u='n'+str(d)+model
            Y=np.stack([old[g+u] for g in G]);x=np.diff(np.log(Y[:,old['mo']]),axis=1)
            t=dat.query("ritardo==@d and modello==@model").copy()
            ix=t[t.paniere=='FULL'];mes=ix.mese.to_numpy();bl=ix.blocco.to_numpy()
            np.testing.assert_allclose(100*np.expm1(x),t.pivot(index='paniere',columns='mese',values='rendimento').loc[G].values,atol=1.e-8)
            np.testing.assert_allclose(Y[:,-1],ref.query("ritardo==@d and modello==@model").set_index('paniere').loc[G].saldo,atol=1.e-6,rtol=0.)
            f=Y[0,-1];a=Y[1:,-1];lr=x[0]-x[1:];den=np.log(f/a)
            w=np.where(abs(den)>1e-10,(f-a)/den,(a+f)/2)
            v=lr*w[:,None];avg=v.mean(0);gap=f-a.mean()
            np.testing.assert_allclose(v.sum(1),f-a,atol=1.e-7);assert abs(avg.sum()-gap)<1e-7
            order=np.argsort(-avg)
            arg=dict(ritardo=d,modello=model)
            for i in range(15):
                ab=a[2*i:2*i+2];pairs.append(dict(**arg,coppia=i+1,A=ab[0],B=ab[1],media=ab.mean(),diff=f-ab.mean()))
            for n in [1,3,5,10]:
                sel=order[:n];y=Y[:,-1]*np.exp(-x[:,sel].sum(1));dv=y[0]-y[1:].mean()
                omit.append(dict(**arg,esclusi=n,mesi=' '.join(mes[sel]),contributo=avg[sel].sum(),quota=100*avg[sel].sum()/gap,completo=y[0],media=y[1:].mean(),scarto=dv))
            for i,dt in enumerate(mes):
                times.append(dict(**arg,mese=dt,blocco=bl[i],contributo=avg[i],completo=100*np.expm1(x[0,i]),media=100*np.expm1(x[1:,i]).mean(),battute=(lr[:,i]>0).sum()))
            for b in [22,47,13]:
                mask=bl==b;val=100*np.expm1(x[:,mask].sum(1))
                groups.append(dict(**arg,blocco=b,euro=avg[mask].sum(),quota=100*avg[mask].sum()/gap,r_full=val[0],r_media=val[1:].mean(),battute=(val[0]>val[1:]).sum(),mesi_avanti=(avg[mask]>0).sum()))
            rows.append(dict(**arg,completo=f,media=a.mean(),divario=gap,mediana=np.median(a),minimo=a.min(),massimo=a.max(),battute=(a<f).sum(),coppie=(a.reshape(15,2).mean(1)<f).sum(),mesi=(avg>0).sum(),peggiore=mes[order[-1]],migliore=mes[order[0]],euro1=avg.max(),calo_full=100*np.min(Y[0]/np.maximum.accumulate(Y[0])-1),calo_media=100*np.min(Y[1:].mean(0)/np.maximum.accumulate(Y[1:].mean(0))-1)))
            for yr in np.unique([m[:4] for m in mes]):
                mask=np.array([m[:4]==yr for m in mes]);val=100*np.expm1(x[:,mask].sum(1))
                sensitivity.append(dict(**arg,anno=yr,mesi=mask.sum(),euro=avg[mask].sum(),r_full=val[0],r_media=val[1:].mean(),battute=(val[0]>val[1:]).sum()))
    for r,k in [(rows,'divario'),(times,'mesi'),(groups,'blocchi'),(omit,'senza'),(pairs,'coppie'),(sensitivity,'anni')]:save(r,k)
if __name__=='__main__':run()
