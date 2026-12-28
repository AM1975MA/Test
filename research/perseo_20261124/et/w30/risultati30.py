"""Sintesi dei risultati, in punti percentuali salvo indicazione. Solo input interni."""
from pathlib import Path
import numpy as np,pandas as pd
from varianti import *
p=Path('W30');q=p/'privato'
def unisci(a,b):return np.concatenate([a,b])
areas=['TR','USA','EU']
groups=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
def read(g,m):
    with np.load(q/f'seg_{g}_{m}.npz') as z:mo=z['mo'][48:];days=pd.DatetimeIndex(z['dates'])
    return days[mo[0]:mo[-1]+1],mo-mo[0]
def write(name,d):d.to_csv(p/(name+'.csv'),index=False,float_format='%.10g')
def depth(v):return 100*(v/np.maximum.accumulate(v,axis=-1)-1.)
def metrics(v,d,mo):
    ret=v[...,1:]/v[...,:-1]-1
    mu=ret.mean(-1);sd=ret.std(-1,ddof=1);down=np.sqrt((np.minimum(0,ret)**2).mean(-1))
    w=depth(v);n=ret.shape[-1]
    peak=np.maximum.accumulate(np.where(w==0,np.arange(len(d)),0),axis=-1)
    def ann(i):return 100*((v[...,i]/v[...,0])**(365.2425/(d[i]-d[0]).days)-1)
    return dict(CAGR=ann(-1),maxDD=w.min(-1),saldo=v[...,-1],Sharpe=np.sqrt(252)*mu/sd,Sortino=np.sqrt(252)*mu/down,
        vol=sd*np.sqrt(252)*100,coda5=100*np.sort(ret,axis=-1)[...,:int(np.ceil(n*.05))].mean(-1),
        ulcer=np.sqrt(np.mean(w**2,-1)),sottopicco=(np.arange(len(d))-peak).max(-1),
        anno24=100*(v[...,mo[12]]/10000-1),anno25=100*(v[...,mo[24]]/v[...,mo[12]]-1),anno26=100*(v[...,-1]/v[...,mo[24]]-1),
        CAGR24_25=ann(mo[24]),maxDD24_25=w[...,:mo[24]+1].min(-1))
def calc():
    rows=[];months=[];curves=[];cross=[];select=[]
    for m in areas:
        d,mo=read('FULL',m)
        for g in groups:
            with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as bb:
                v=unisci(a['v'],bb['v']);choices=a['sel'];vals=metrics(v,d,mo)
                lim=unisci(a['lim'],bb['lim'])
                ch=np.zeros(len(labels),int)
                for key in ['wt','cap','mult','shift','ids','mode','br','shock']:
                    val=unisci(a[key],bb[key])
                    flag=np.any((val!=val[0]).reshape(len(labels),len(d)-1,-1),-1)
                    if key=='wt':different=flag
                    else:different|=flag
                ch=different.sum(1)
                for i,(l,r,b) in enumerate(choices):
                    select.append((m,g,str(d[mo[i]])[:10],grid[l],grid[r],grid[b]))
                mr=v[:,0,mo[1:]]/v[:,0,mo[:-1]]-1
                if g=='FULL':
                    for j,t in enumerate(d):
                        curves.append([m,str(t)[:10],*v[:,0,j]])
                    for j,(b,e) in enumerate(zip(mo,mo[1:])):
                        x=np.concatenate((v[:,0,:b+1],v[:,0,e+1:]*v[:,0,b,None]/v[:,0,e,None]),axis=1)
                        ann=100*((x[:,-1]/10000)**(365.2425/((d[-1]-d[0]).days-(d[e]-d[b]).days))-1)
                        dd=depth(x).min(-1)
                        for i,k in enumerate(labels):
                            months.append([m,k,str(d[b])[:7],100*mr[i,j],ann[i]-ann[0],dd[i]-dd[0]])
                for i,k in enumerate(labels):
                    for j,sc in enumerate(scenes):
                        f=(bb if k in extra else a)[k+'_'+sc]
                        row=dict(area=m,gruppo=g,metodo=k,scenario=sc,**{key:x[i,j] for key,x in vals.items()},
                            ordini=len(f),acquisti=sum(f['qty']>0),stop=f['stop'].sum(),costi=f['fee'].sum(),giorni_modificati=ch[i],rifiuti=lim[i,j,3],coda_finale=lim[i,j,5],stop_parziali=lim[i,j,2])
                        for key in ['CAGR','maxDD','CAGR24_25','maxDD24_25','sottopicco','coda5','ulcer']:
                            row['d'+key]=vals[key][i,j]-vals[key][0,j]
                        row['vsR']=vals['CAGR'][i,j]-vals['CAGR'][labels.index('UNICA'),j]
                        rows.append(row)
        print(m,flush=True)
    data=pd.DataFrame(rows)
    assert len(data)==17205
    full=data[data.gruppo=='FULL']
    write('privato/dettaglio',data)
    write('cataloghi',full)
    write('privato/scelte',pd.DataFrame(select,columns='area gruppo data SELETTORE PRUDENTE MODULI'.split()))
    write('privato/curve',pd.DataFrame(curves,columns=['area','data']+labels))
    month=pd.DataFrame(months,columns='area metodo mese rendimento dCAGR_senza dmaxDD_senza'.split())
    write('privato/mesi',month)
    omission=month.groupby(['area','metodo']).agg(minCAGR=('dCAGR_senza','min'),maxCAGR=('dCAGR_senza','max'),
        minDD=('dmaxDD_senza','min'),maxDD=('dmaxDD_senza','max'),mesiDDmigliore=('dmaxDD_senza',lambda x:(x>1e-8).sum())).reset_index()
    write('esclusioni',omission)
    for (m,k,sc),a in data[data.gruppo!='FULL'].groupby(['area','metodo','scenario']):
        assert len(a)==30
        row=dict(area=m,metodo=k,scenario=sc)
        for col in ['CAGR','maxDD','Sharpe','Sortino','sottopicco','ulcer','dCAGR','dmaxDD','dCAGR24_25','dmaxDD24_25','dsottopicco','dcoda5','vsR','ordini','costi']:
            row[col]=a[col].median()
        row.update(p10=a.CAGR.quantile(.1),codaDD=a.maxDD.quantile(.1),meglioR=(a.vsR>1e-8).sum(),meglioBP=(a.dCAGR>1e-8).sum(),
          meglioDD=(a.dmaxDD>1e-8).sum(),pariDD=(abs(a.dmaxDD)<=1e-8).sum(),
          entrambi=((a.dCAGR>=-1e-8)&(a.dmaxDD>1e-8)).sum(),entro1=((a.dCAGR>=-1)&(a.dmaxDD>1e-8)).sum())
        cross.append(row)
    med=pd.DataFrame(cross)
    write('panieri',med)
    assert len(full)==555 and len(med)==555
    f=full.query("scenario=='vigilia'").set_index(['metodo','area'])
    s=med.query("scenario=='vigilia'").set_index(['metodo','area'])
    result=[]
    for k in labels:
        a=f.loc[k];b=s.loc[k];eu=b.loc['EU'];ref=s.loc['BP','EU']
        h=full[(full.metodo==k)&(full.scenario.isin(scenes[1:]))]
        hh=month[month.metodo==k]
        x=dict(metodo=k,minCAGR=a.dCAGR.min(),minDD=a.dmaxDD.min(),minMedCAGR=b.dCAGR.min(),minMedDD=b.dmaxDD.min(),
            vittorieEU=eu.meglioR,dCEU=eu.dCAGR,dp10EU=eu.p10-ref.p10,dCodaEU=eu.codaDD-ref.codaDD,
            minStressCAGR=h.dCAGR.min(),minStressDD=h.dmaxDD.min(),min24CAGR=a.dCAGR24_25.min(),min24DD=a.dmaxDD24_25.min(),
            minEsclCAGR=hh.dCAGR_senza.min(),minEsclDD=hh.dmaxDD_senza.min())
        result.append(x)
    a=pd.DataFrame(result)
    a['stretto']=(a.minCAGR>=-1e-8)&(a.minDD>1e-8)
    a['tolleranza']=(a.minCAGR>=-1)&(a.minDD>1e-8)
    a['mediane']=(a.minMedCAGR>=-1)&(a.minMedDD>1e-8)
    a['EU']=(a.vittorieEU>=16)&(a.dCEU>=-1e-8)&(a.dp10EU>=-1e-8)&(a.dCodaEU>=-1e-8)
    a['stress']=(a.minStressCAGR>=-1)&(a.minStressDD>=-1)
    a['base_ok']=a.tolleranza&a.mediane&a.EU
    write('criteri',a)
    print(a[['metodo','minCAGR','minDD','minMedCAGR','minMedDD','vittorieEU','dCEU','dp10EU','dCodaEU']].round(2).to_string(index=False))
if __name__=='__main__':calc()
