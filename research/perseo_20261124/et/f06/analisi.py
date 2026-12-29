"""Esiti e confronti di F06, F06B e F06C. Argomenti directory simulazioni e nuova uscita."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
P,U=map(Path,sys.argv[1:3])
U.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']
G=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
scen=['c1','c2','s1','s2']
fam={'F06':'G-C E-G D-G ED-G Q-G V-G ED-E ED-D',
     'F06B':'A-G T-G EA-G ET-G EQ-G EQA-G EQT-G EA-E ET-E EQ-E EQ-Q EQA-EQ EQT-EQ EA-A ET-T EQA-EA EQT-ET',
     'F06C':'EJ-E EK-E EX-E EJ-G EK-G EX-G'}
def save(df,name):
    f=U/(name+'.csv')
    pd.DataFrame(df).to_csv(f,index=False,float_format='%.10g')
    if f.stat().st_size>122000:print('GRANDE',name,f.stat().st_size)
def anni(v,d):
    y=pd.DatetimeIndex(d).year
    ii=np.r_[0,np.flatnonzero(y[1:]!=y[:-1])+1,len(d)-1]
    return {str(y[i]):100*(v[j]/v[i]-1) for i,j in zip(ii,ii[1:])}
rows=[];files=[];tagli=[];anniout=[];mesi=[];wide={}
for m in areas:
    for tag in ['test','extra','rischio']:
        a=pd.read_csv(P/f'{m}_{tag}.csv')
        assert len(a)==dict(test=948,extra=952,rischio=408)[tag]
        assert a.err_prenotazione.max()<1e-6 and not a.senza_pc.sum()
        assert a.loc[a.metodo!='C','anticipati'].sum()==0
        if tag=='rischio':assert not a.attese_dati.sum()
        files.append(a)
        tagli.append(pd.read_csv(P/f'{m}_{tag}tagli.csv').assign(area=m))
        with np.load(P/f'{m}_{tag}nav.npz') as v:
            days=v['days']
            cuts=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
            assert len(cuts)==83 and cuts[-1]==len(days)-1
            for z in a.itertuples():
                y=v[z.chiave]
                b=0 if z.periodo=='lungo' else 48
                cal=days[cuts[b]:]
                assert len(y)==len(cal) and y[0]==10000 and abs(z.finale-y[-1])<1e-6
                dd=y/np.maximum.accumulate(y)-1
                end=dd.argmin();start=y[:end+1].argmax()
                assert abs(100*dd[end]-z.MaxDD)<1e-7
                logs=np.diff(np.log(y[cuts[b:]-cuts[b]]))*100
                assert np.isclose(logs.sum(),100*np.log(y[-1]/10000))
                if z.ramo=='H' and not b:wide[m,z.gruppo,z.scenario,z.metodo]=logs
                if z.gruppo=='FULL':
                    d=dict(area=m,periodo=z.periodo,ramo=z.ramo,scenario=z.scenario,metodo=z.metodo)
                    anniout.append(dict(**d,picco=str(cal[start])[:10],minimo=str(cal[end])[:10],MaxDD=z.MaxDD,**anni(y,cal)))
                    if z.scenario=='c1' and z.ramo=='H' and not b:
                        mesi.append(pd.Series(logs,index=[str(x)[:7] for x in days[cuts[:-1]]],name=m+'_'+z.metodo))
    save(pd.read_csv(P/f'{m}_locale.csv'),'locale_'+m)
a=pd.concat(files,ignore_index=True)
assert not a.duplicated(['area','chiave']).any()
print('totali',len(a),a.ordini.sum(),a.allarmi.sum(),a.anticipati.sum(),a.senza_pc.sum(),a.attese_dati.sum())
for m in areas:
    save(a[(a.area==m)&(a.gruppo=='FULL')].drop(columns=['area','gruppo','chiave','inizio','fine','iniziale','totale','err_prenotazione']),'cataloghi_'+m)
save(anniout,'anni')
save(pd.concat(mesi,axis=1).rename_axis('mese').reset_index(),'mesi_log')
save(pd.concat(tagli),'troncamenti')
save(pd.read_csv(P/'TR_isolati.csv'),'episodi_TR')
save(a.groupby(['area','periodo','ramo','scenario','metodo']).agg(conti=('CAGR','size'),anticipati=('anticipati','sum'),segnali_bloccati=('prima_bloccata','sum'),nuovi=('nuovi','sum'),stop_ingresso=('nuovi_stop','sum'),sotto_barriera=('nuovi_gap','sum'),giorni_oltre_due=('extra_due','sum'),rinvii=('rinvii','sum'),uscite_coda=('uscite_coda','sum'),errori_pc=('senza_pc','sum')).reset_index(),'controlli')
idx=a[(a.ramo=='H')&(a.periodo=='lungo')].set_index(['area','gruppo','scenario','metodo'])
colonne='CAGR MaxDD fino2025 nel2026 Calmar Sortino ordini costi'.split()
X=idx[colonne].to_dict('index')
def freq(n,b):
    rng=np.random.default_rng(29032026)
    starts=rng.integers(n,size=(10000,(n+b-1)//b))
    indices=((starts[:,:,None]+np.arange(b))%n).reshape(len(starts),-1)[:,:n]
    f=np.zeros((10000,n))
    np.add.at(f,(np.arange(10000)[:,None],indices),1.)
    assert (f.sum(1)==n).all()
    return f
freqs={(n,b):freq(n,b) for n in (82,72) for b in (3,6,12)}
for name,s in fam.items():
    pairs=[p.split('-') for p in s.split()]
    tables=[];diff=[]
    for sc in scen:
        cols=[];keys=[]
        for m in areas:
            for i,j in pairs:
                k=dict(area=m,scenario=sc,prova=i,base=j)
                d={}
                for v in colonne:
                    u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                    d['delta_'+v]=u[0];d['med_'+v]=np.median(u[1:])
                    if v=='CAGR':c=u[1:];d['vittorie']=int((c>1e-8).sum());d['pari']=int((abs(c)<=1e-8).sum())
                    if v=='MaxDD':d['entrambi']=int(((c>1e-8)&(u[1:]>=-1e-8)).sum())
                    if v=='fino2025':d['vittorie_fino2025']=int((u[1:]>1e-8).sum())
                tables.append({**k,**d})
                vals=np.array([wide[m,g,sc,i]-wide[m,g,sc,j] for g in G])
                for group,x in [('catalogo',vals[0]),('meta',vals[1:].mean(0))]:
                    cols.append(x);keys.append(dict(**k,gruppo=group))
                    top=x.argsort()[-3:]
                    diff.append(dict(**keys[-1],totale=x.sum(),prima2026=x[:72].sum(),nel2026=x[72:].sum(),positivi=(x>1e-9).sum(),negativi=(x< -1e-9).sum(),migliore=str(np.datetime64('2020-01','M')+int(top[-1])),vantaggio=x.max(),senza1=x.sum()-x.max(),senza3=x.sum()-x[top].sum()))
        arr=np.stack(cols,axis=1)
        bands=[]
        for n in [82,72]:
            v=arr[:n];estimate=12*v.mean(0)
            for b in (3,6,12):
                ys=(freqs[n,b]@v)*(12/n)
                sd=ys.std(0,ddof=1);ok=sd>1e-10
                mx=(abs((ys[:,ok]-estimate[ok])/sd[ok])).max(1)
                crit=np.quantile(mx,.95,method='higher')
                for t,k in enumerate(keys):
                    z=crit*sd[t] if ok[t] else np.nan
                    bands.append(dict(**k,mesi=n,blocco=b,famiglia=len(keys),attivi=int(ok.sum()),log_annuo=estimate[t],se=sd[t],critico=crit,basso=estimate[t]-z,alto=estimate[t]+z,p_maxT=(1+(mx>=abs(estimate[t]/sd[t])).sum())/10001 if ok[t] else np.nan))
        save(bands,'bande_'+name+'_'+sc)
    save(tables,'confronti_'+name);save(diff,'differenze_log_'+name)
    print(name,len(tables),'confronti su 31 composizioni',len(diff),'serie')
