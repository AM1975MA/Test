"""F07, F07B e F07C. Da sim3 a risultati. Usare le serie di una singola esecuzione."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
P,U=map(Path,sys.argv[1:3])
U.mkdir(parents=True,exist_ok=True)
areas='TR USA EU'.split()
S='c1 c2 s1 s2'.split()
G=['FULL']+[f'{j:02}{side}' for j in range(1,16) for side in 'AB']
names=list('HIFRPMTNLVDCABQS')
pairs=[(x,y) for x in 'RPMTNLVDCABQS' for y in 'HF']+[('I','H'),('F','H'),('S','L')]
def save(df,name):
    pd.DataFrame(df).to_csv(U/(name+'.csv'),index=False,float_format='%.10g')
def intervalli():
    return [*zip([0,36,48,0,0],[36,48,82,72,82],['inizio','2023','dal2024','fino2025','tutto'])]
def underwater(y,days):
    ix=np.r_[np.flatnonzero(y>=np.maximum.accumulate(y)),len(y)-1]
    d=(np.diff(days[ix])/np.timedelta64(1,'D')).astype(int);r=d.argmax()
    p,q=ix[r],ix[r+1]
    return dict(pausa_giorni=d[r],picco=days[p],ritorno_o_fine=days[q],recuperato=y[q]>=y[p],perdita=100*(y[p:q+1].min()/y[p]-1))
X={};mat={};anni=[];pause=[];errori=[];esiti=[];cut=[];scelte=[]
for m in areas:
    e=pd.read_csv(P/f'{m}_esiti.csv')
    assert e.chiave.nunique()==len(e)==2048
    save(e[e.gruppo=='FULL'],'cataloghi_'+m)
    for r in e[e.periodo=='lungo'].to_dict('records'):X[m,r['gruppo'],r['scenario'],r['regola']]=r
    cut.append(pd.read_csv(P/f'{m}_tagli.csv'))
    dec=pd.read_csv(P/f'{m}_decisioni.csv')
    with np.load(P/f'{m}_nav.npz') as z:
        days=z['days']
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        assert len(mo)==83
        for g in G:
            for sc in S:
                for x in names:
                    y=z[f'lungo_{g}_{sc}_{x}']
                    mat[m,g,sc,x]=100*np.diff(np.log(y[mo]))
                    if g!='FULL':continue
                    k=dict(area=m,scenario=sc,regola=x)
                    pause.append({**k,**underwater(y,days)})
                    for t in range(0,82,12):
                        a,b=mo[t],mo[min(82,t+12)];v=y[a:b+1]
                        anni.append({**k,'anno':2020+t//12,'saldo':v[-1],'rendimento':100*(v[-1]/v[0]-1),'calo':100*(v/np.maximum.accumulate(v)-1).min()})
            if g!='FULL':continue
            u=np.minimum(mo+1,len(days)-1)
            t=dec[dec.gruppo==g].sort_values('t').reset_index(drop=True).copy()
            t['apertura']=days[u[:-1]];t['fine']=days[u[1:]]
            log={}
            for x in names:
                y=z[f'lungo_{g}_c1_{x}']
                log[x]=np.diff(np.log(y[u]))*100
                t['rend_'+x]=100*np.expm1(log[x]/100)
            h,i=log['H'],log['I']
            t['meglio_H']=h>i
            t['voto_giusto']=np.where(t.t<3,np.nan,(t.forte==(h>i)).astype(float))
            t['previsto_I']=t.I_M>0
            t['cassa_M']=t.I_M+t.H_M<1
            save(t,'segnali_'+m)
            for a,b,tag in intervalli():
                window=(t.t>=max(a,3))&(t.t<b)
                k=dict(area=m,periodo=tag)
                scelte.append({**k,'mesi':int(window.sum()),'corretti':(t.voto_giusto[window]==1).sum(),
                    'H_superiore':int((window & (h>i)).sum()),'forte':(window&t.forte).sum(),
                    'mesi_negativi_indice':(window & (i<0)).sum(),'corretti_indice':(window&(t.positivo==(i>0))).sum(),
                    'preavvio_N':max(0,min(12,b)-a),'cambi_N':int((t.scelta.iloc[a:b].values[1:]!=t.scelta.iloc[a:b].values[:-1]).sum()),
                    **{'scelta_'+x:int((t.scelta.iloc[max(a,12):b]==x).sum()) for x in 'HFRPMT'}})
                for x in names[3:]:
                    for target,condition,alt in [('indice',t['I_'+x]>0,i),('cassa',t['H_'+x]+t['I_'+x]<1,np.zeros(82))]:
                        periodo=(t.t>=a)&(t.t<b)
                        hit=periodo&condition
                        pos=hit&(h>alt);neg=hit&(h<alt)
                        delta=(log[x]-h)
                        errori.append(dict(**k,regola=x,sposta=target,mesi=hit.sum(),meglio_H=pos.sum(),meglio_sostituto=neg.sum(),
                            divario_H_log_se_H_meglio=(h-alt)[pos].sum(),divario_H_log_se_H_peggio=(h-alt)[neg].sum(),
                            delta_conto_se_H_meglio=delta[pos].sum(),delta_conto_se_H_peggio=delta[neg].sum(),
                            delta_conto_durante=delta[hit].sum(),delta_conto_altri=delta[periodo&~condition].sum()))
            save([dict(area=m,regola=x,**{str(days[mo[t]])[:7]:mat[m,g,'c1',x][t] for t in range(82)}) for x in names],'mesi_log_'+m)
save(anni,'anni');save(pause,'pause');save(errori,'errori');save(scelte,'voti');save(pd.concat(cut),'tagli')
def freq(n,b):
    rng=np.random.default_rng(29032026)
    starts=rng.integers(n,size=(10000,(n+b-1)//b))
    ix=((starts[:,:,None]+np.arange(b))%n).reshape(len(starts),-1)[:,:n]
    f=np.zeros((10000,n))
    np.add.at(f,(np.arange(len(f))[:,None],ix),1.)
    assert (f.sum(1)==n).all()
    return f
freqs={(n,b):freq(n,b) for n in (82,72) for b in (3,6,12)}
for sc in S:
    cols=[];keys=[];tables=[]
    for m in areas:
        for i,j in pairs:
            k=dict(area=m,scenario=sc,prova=i,base=j)
            d={};diff={}
            for v in ['CAGR','MaxDD','inizio','DD_inizio','nel2023','dal2024','fino2025','Calmar','costi','ordini']:
                u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                d['delta_'+v]=u[0];d['med_'+v]=np.median(u[1:]);diff[v]=u
            c=diff['CAGR'][1:];dd=diff['MaxDD'][1:]
            d.update(vittorie=(c>1e-8).sum(),pari=(abs(c)<=1e-8).sum(),entrambi=((c>1e-8)&(dd>=-1e-8)).sum(),
                vittorie_inizio=(diff['inizio'][1:]>1e-8).sum(),vittorie_fino2025=(diff['fino2025'][1:]>1e-8).sum(),
                requisiti=(d['delta_inizio']>1e-8 and d['delta_CAGR']>=-1e-8 and d['delta_MaxDD']>=-1e-8 and d['med_CAGR']>1e-8))
            tables.append({**k,**d})
            vals=np.stack([mat[m,g,sc,i]-mat[m,g,sc,j] for g in G])
            for group,x in [('catalogo',vals[0]),('meta',vals[1:].mean(0))]:
                cols.append(x);keys.append(dict(**k,gruppo=group))
    save(tables,'confronti_'+sc)
    arr=np.stack(cols,axis=1)
    assert arr.shape==(82,174)
    for tipo in ['piano','esteso','completo']:
        ii=np.array([r['prova'] in 'RPMTNIF' or (tipo=='esteso' and r['prova'] in 'LVDCA') or tipo=='completo' for r in keys])
        ix=np.flatnonzero(ii)
        assert len(ix)==dict(piano=72,esteso=132,completo=174)[tipo]
        bands=[]
        for n in [82,72]:
            v=arr[:n,ii];estimate=12*v.mean(0)
            for b in (3,6,12):
                ys=(freqs[n,b]@v)*(12/n)
                sd=ys.std(0,ddof=1);ok=sd>1e-10
                mx=(abs((ys[:,ok]-estimate[ok])/sd[ok])).max(1)
                crit=np.quantile(mx,.95,method='higher')
                for t,q in enumerate(ix):
                    z=crit*sd[t] if ok[t] else np.nan
                    bands.append(dict(**keys[q],mesi=n,blocco=b,famiglia=len(ix),attivi=int(ok.sum()),log_annuo=estimate[t],se=sd[t],critico=crit,basso=estimate[t]-z,alto=estimate[t]+z,p_maxT=(1+(mx>=abs(estimate[t]/sd[t])).sum())/10001 if ok[t] else np.nan))
        save(bands,'bande_'+tipo+'_'+sc)
    print(sc,len(tables),'confronti',len(cols),'serie')
