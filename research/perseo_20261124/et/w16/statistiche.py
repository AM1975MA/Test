from pathlib import Path
import numpy as np,pandas as pd
B=Path('W16')
rng=np.random.default_rng(16027)
out=[];paired=[];monthly=[];coverage=[]
sel=pd.read_csv('W11/scelte.csv')
names=pd.read_csv(B/'nomi.csv')
for m in ['TR','USA','EU']:
 f=np.load(B/f'{m}_ris.npz')
 d=pd.DatetimeIndex(f['dates']);mo=f['mo'][48:]
 dates=d[mo[:-1]].to_period('M').astype(str)
 assert list(dates)==list(pd.period_range('2024-01','2026-10',freq='M').astype(str))
 s=sel[sel.area==m].pivot(index='mese',columns='modello',values='scelta')
 use=pd.DataFrame(dict(mese=dates,ramo=s.Esteso_graduale.str[0].to_numpy()))
 u=use.merge(names[names.area==m],validate='1:1')
 assert len(u)==34
 coverage.append([m,(s.Esteso_graduale!=s.Esteso_libero).sum(),sum(u.ramo=='H'),u.eleggibili.sum(),(u.eleggibili-u.validi).sum(),100*(1-u.validi.sum()/u.eleggibili.sum())])
 for period,i,j in [('tot',0,34),('2024',0,12),('2025',12,24),('2026',24,34)]:
    N=j-i;yrs=(d[mo[j]]-d[mo[i]]).days/365.2425
    scale=yrs if i==0 and j==34 else 1.
    def rate(x):return 100*np.expm1(x.sum(axis=-1)/scale)
    xx={}
    for k in ['G','M','L','G50','M50','L50']:
        v=f[k][mo[i]-mo[0]:mo[j]-mo[0]+1];o=f[k+'_ord']
        o=o[(o['day']>=mo[i])&(o['day']<mo[j])]
        x=np.diff(np.log(f[k][mo-mo[0]]))[i:j];xx[k]=x
        if period=='tot':monthly.extend([[m,k,t,100*np.expm1(b)] for t,b in zip(dates,x)])
        r=v[1:]/v[:-1]-1
        assert abs(np.exp(x.sum())-v[-1]/v[0])<1e-10
        st=o[o['stop']==1]
        out.append([m,period,k,rate(x),v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*(v/np.maximum.accumulate(v)-1).min(),len(o),len(st),o['fee'].sum(),np.sum(abs(st['qty'])*st['price']*.001/.999)])
    for block in [6,3]:
        ix=((rng.integers(N,size=(10000,(N+block-1)//block,1))+np.arange(block))%N).reshape(10000,-1)[:,:N]
        for a,b in [('G','M'),('G','L'),('L','M'),('G50','M50'),('G50','L50'),('L50','M50')]:
            x=xx[a];y=xx[b];delta=rate(x[ix])-rate(y[ix])
            diff=100*(np.exp(x)-np.exp(y))
            top=np.argsort(x-y)[-3:];rest=np.ones(N,bool);rest[top]=False
            roll=np.convolve(x-y,np.ones(12),'valid') if N>=12 else np.array([])
            paired.append([m,period,a+'-'+b,block,rate(x)-rate(y),*np.percentile(delta,[2.5,97.5]),sum(diff>1e-9),sum(abs(diff)<=1e-9),N,np.mean(diff),np.median(diff),sum(roll>1e-10),len(roll),rate(x[rest])-rate(y[rest]),' '.join(dates[i:j][top])])
for name,rows,cols in [('serie',out,'area periodo serie CAGR_o_rendimento saldo Sharpe calo_pct ordini stop commissioni_e_15pb extra_stop'),('coppie',paired,'area periodo confronto blocco delta_pp p025 p975 vinti pari mesi media_pp mediana_pp finestre12_vinte finestre12 delta_senza3 mesi_rimossi'),('mesi',monthly,'area serie mese rendimento_pct'),('copertura',coverage,'area scelte_diverse_GL mesi_H eleggibili esclusi esclusi_pct')]:
 df=pd.DataFrame(rows,columns=cols.split())
 df.to_csv(B/(name+'.csv'),index=False,float_format='%.9g')
 if name in ['serie','coppie']:print(df[(df.periodo=='tot') & (df.blocco==6 if name=='coppie' else True)].round(3).to_string(index=False))
