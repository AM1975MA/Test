"""Sintesi da NAV e ordini simulati. Contrasti definiti nel piano prima degli esiti."""
from pathlib import Path
import pandas as pd,numpy as np
assert __debug__
w=Path('W23');p=w/'privato'
read=lambda f:pd.read_csv(p/(f+'.csv'),float_precision='round_trip')
df=read('conti');scales=read('scale');fits=read('fit');qtr=read('trimestri')
area=['TR','USA','EU'];gs=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
names=['R','R010','D','XD101','D_I','XD101_I','D_EXT','X_EXT','X_SCALA_OLD','D_A','XD101_A']
contr={'principale':[('D_I','D'),('XD101_I','XD101'),('D_I','R010'),('XD101_I','R010'),('XD101_I','D_I'),('D_I','R'),('XD101_I','R')],
       'ammissioni':[('D_A','D_I'),('XD101_A','XD101_I'),('D_A','R010'),('XD101_A','R010')],
       'passaggi':[('D_EXT','D'),('D_I','D_EXT'),('X_EXT','XD101'),('X_SCALA_OLD','X_EXT'),('XD101_I','X_SCALA_OLD')]}
def save(f,name,cols=None):
    if cols:f=pd.DataFrame(f,columns=cols.split())
    f.to_csv(w/(name+'.csv'),index=False,float_format='%.12g')
    return f
assert len(df)==93*11*3 and not df.duplicated(['gruppo','area','scenario','metodo']).any()
assert len(scales)==3162*3 and scales.distacco.min()>=18 and scales.embargo.min()>=5
assert df.erroreNAV.max()<1e-6 and df.cassaMin.min()>-1e-6 and df.saldo.min()>0
assert len(fits)==3596 and (fits.ultimo_target<fits.mese+'-01').all() and (fits.ultima_ammissione<fits.mese+'-01').all()
assert len(qtr)==744 and qtr.errore_S11.max()<1e-10
for f in [df,scales]:f['ambito']=np.where(f.gruppo=='FULL','catalogo','panieri')
def agg(t):
    x=t.groupby(['ambito','area','scenario','metodo'])
    return x.agg(n=('CAGR','count'),CAGR=('CAGR','median'),p10=('CAGR',lambda a:a.quantile(.1)),minimo=('CAGR','min'),perdite=('CAGR',lambda a:(a<0).sum()),maxDD=('maxDD','median'),DDpeggiore=('maxDD','min'),Sharpe=('Sharpe','median'),vol=('vol','median'),saldo=('saldo','median'),ordini=('ordini','median'),costi=('costi','median'),stop=('stop','median'),anno24=('anno24','median'),anno25=('anno25','median'),anno26=('anno26','median')).reset_index()
sumtab=save(agg(df),'risultati')
save(df.query("ambito=='catalogo'"),'cataloghi')
comp=[];tol=1e-8
for (m,kind,sc),b in df.groupby(['area','ambito','scenario']):
    subset=gs[1:] if kind=='panieri' else gs[:1]
    sub={key:t.set_index('gruppo').loc[subset] for key,t in b.groupby('metodo')}
    for family,pairs in contr.items():
        for x,y in pairs:
            a,r=sub[x],sub[y]
            z=a.select_dtypes('number')-r.select_dtypes('number')
            dc=z.CAGR;dd=z.maxDD;plus=dc>tol;less=dc<-tol;both=plus&(dd>tol)
            comp.append([m,kind,sc,family,x,y,dc.median(),dc.quantile(.1),dc.min(),dc.max(),plus.sum(),(abs(dc)<=tol).sum(),less.sum(),dd.median(),(dd>tol).sum(),both.sum(),z.Sharpe.median(),z.vol.median(),z.costi.median(),z.saldo.median(),z.stop.median(),z.ordini.median(),int(z.stop.sum()),int((abs(dd)>tol).sum())])
c=save(comp,'confronti','area ambito scenario famiglia modello confronto delta p10 minimo massimo meglio pari peggio deltaDD difende entrambi deltaSharpe deltaVol deltaCosti deltaSaldo deltaStop deltaOrdini totaleDeltaStop cambiaDD')
s=read('propagazione')
s['ambito']=np.where(s.gruppo=='FULL','catalogo','panieri')
save(s.groupby(['ambito','area','fonte']).sum(numeric_only=True).reset_index(),'propagazione')
liq=read('volumi');liq['ambito']=np.where(liq.gruppo=='FULL','catalogo','panieri')
save(liq.groupby(['ambito','scenario','metodo']).sum(numeric_only=True).reset_index(),'volumi_TR')
t=scales.pivot(index=['ambito','area','gruppo','mese'],columns='fonte',values='coeff').reset_index()
t['I_meno_O']=t.I-t.O;t['A_meno_O']=t.A-t.O
save(t.groupby(['ambito','area']).agg(n=('O','count'),scala_originale=('O','mean'),scala_I=('I','mean'),scala_A=('A','mean'),scarto_assoluto_I=('I_meno_O',lambda x:x.abs().mean()),riduzioni_I=('I_meno_O',lambda x:(x< -1e-12).sum()),aumenti_I=('I_meno_O',lambda x:(x>1e-12).sum())).reset_index(),'esposizione')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.stack([np.bincount(v,minlength=34) for v in idx])
reps={k:[] for k in contr};cells={k:[] for k in contr};periods=[];trace=[];monthly=[]
for m in area:
    series=[]
    for group in gs:
        with np.load(p/(group+'_'+m+'.npz')) as file:
            st=int(file['start']);d=pd.DatetimeIndex(file['dates']);mo=file['month']
            dates=d[st+mo];years=(dates[-1]-dates[0]).days/365.2425
            series.append(np.stack([np.diff(np.log(file[n][mo])) for n in names]))
            if group=='FULL':
                for n in names:
                    for date,value in zip(dates,file[n][mo]):trace.append([m,n,str(date.date()),value])
    logs=np.stack(series,axis=1)
    assert logs.shape==(11,31,34)
    dur=np.diff(dates.values).astype('timedelta64[D]').astype(float)
    def annual(a,days):return np.expm1(a.sum(-1)*(365.2425/days.sum()))*100
    ori=annual(logs,dur)
    boot=np.expm1((logs@C.T)/years)*100
    for family,pairs in contr.items():
        for x,y in pairs:
            i,j=names.index(x),names.index(y)
            v=ori[i]-ori[j];b=boot[i]-boot[j]
            for kind,subset in [('panieri',slice(1,None)),('catalogo',slice(0,1))]:
                theta=np.median(v[subset])
                match=c[(c.area==m)&(c.scenario=='base')&(c.ambito==kind)&(c.modello==x)&(c.confronto==y)]
                assert len(match)==1 and abs(theta-match.delta.iloc[0])<1e-9
                if family!='passaggi':
                    reps[family].append(np.median(b[subset],axis=0))
                    cells[family].append([family,m,kind,x,y,theta])
                ex=[]
                for k,dt in enumerate(dates[:-1]):
                    keep=np.arange(34)!=k
                    a=annual(logs[[i,j],subset,:][:,:,keep],dur[keep])
                    ex.append(np.median(a[0]-a[1]))
                    w1=100*np.expm1(logs[i,subset,k]);w2=100*np.expm1(logs[j,subset,k])
                    monthly.append([m,kind,x,y,str(dt)[:7],np.median(w1-w2),np.sum(w1>w2+tol),np.sum(w1<w2-tol)])
                a=annual(logs[[i,j],subset,:24],dur[:24])
                periods.append([m,kind,x,y,theta,np.median(a[0]-a[1]),min(ex),str(dates[np.argmin(ex)])[:7],max(ex),str(dates[np.argmax(ex)])[:7],sum(np.array(ex)>tol)])
r=[]
for family,n in [('principale',42),('ammissioni',24)]:
    assert len(cells[family])==n
    bs=np.array(reps[family]);th=np.array([v[-1] for v in cells[family]])
    se=bs.std(1,ddof=1);ok=se>1.e-10
    q=np.quantile((abs(bs[ok]-th[ok,None])/se[ok,None]).max(0),.95)
    for row,s in zip(cells[family],se):
        a=row[-1];r.append(row+[s,a-q*s if s>1e-10 else np.nan,a+q*s if s>1e-10 else np.nan,q])
res=save(r,'intervalli','famiglia area ambito modello confronto delta dev inf sup soglia')
save(periods,'periodi','area ambito modello confronto delta senza2026 minimo_omissione mese_tolto_min massimo_omissione mese_tolto_max omissioni_positive')
save(monthly,'mensili','area ambito modello confronto mese scarto_mensile vincenti perdenti')
save(trace,'curve','area metodo data saldo')
print('Conti',len(df),'massimo errore NAV',df.erroreNAV.max(),'minimo cassa',df.cassaMin.min())
print('Fit eseguiti',fits.stimato.sum(),'su',len(fits),'minimo righe',fits.n.min(),'minimo date',fits.date.min())
print('S11',len(qtr),'verifiche, errore massimo',qtr.errore_S11.max())
print('Finestre',len(scales)//3,'taglio minimo',scales.distacco.min(),'embargo minimo',scales.embargo.min(),'gruppi minimi',scales.gruppi_fit.min())
for fam,t in res.groupby('famiglia'):
    print(fam,len(t),'intervalli stimabili',t.inf.notna().sum(),'escludono zero',((t.inf>0)|(t.sup<0)).sum())
