"""Appendice I, effetti sulle due finestre. Nessuna modifica alle misure di P."""
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
from pathlib import Path
from criteri import G,S,eta
out=Path('f22/contrasto')
def write(a,n):pd.DataFrame(a).to_csv(out/(n+'.csv'),index=False,float_format='%.10g')
def ret(r):return 100*np.expm1(r.sum())
def date(k):return str(d[k])[:10] if k is not None else ''
def intervallo(v):
    et=eta(v);tf=et[a+1:b+1]
    sub=v[a:b+1];local=eta(sub)
    dd=100*(v/np.maximum.accumulate(v)-1)
    j=int(np.argmin(dd[a+1:b+1]))+a+1
    u=int(np.argmax(tf))+a+1;p=u-et[u]
    ix=np.flatnonzero(v[u+1:]>=v[p]);fin=int(u+1+ix[0]) if ix.size else None
    return dict(stallo82=(et[1:]>=63).sum(),DD82=dd.min(),CAGR82=100*((v[-1]/v[0])**(365.2425/((d[-1]-d[0])/np.timedelta64(1,'D')))-1),r82=100*(v[-1]/v[0]-1),max82=et.max(),sedute=b-a,stallo=(tf>=63).sum(),stallo_azzerato=(local[1:]>=63).sum(),
        attesa_max=int(tf.max()),attesa_locale=int(local.max()),sotto=(tf>0).sum(),
        stallo22=(et[a+1:mo[36]+1]>=63).sum(),stallo23=(et[mo[36]+1:mo[48]+1]>=63).sum(),stallo24=(et[mo[48]+1:b+1]>=63).sum(),
        picco_pausa=date(p),recupero_pausa=date(fin),giorni_pausa=int((d[fin]-d[p])/np.timedelta64(1,'D')) if fin else np.nan,
        picco_dd=date(j-et[j]),minimo=date(j),calo=dd[j],calo_locale=100*(sub/np.maximum.accumulate(sub)-1).min(),
        profondita_media=dd[a+1:b+1].mean(),sotto_base=(sub[1:]<sub[0]).sum(),
        piu_12mesi=(v[mo[36:61]]>v[mo[24:49]]).sum())
def rimuovi(r,z,mask,n):
    ii=np.flatnonzero(mask);ii=ii[np.argsort(-(r-z)[ii],kind='stable')]
    ix=ii[n:]
    return ', '.join(labels[ii[:n]]),ret(r[ix])-ret(z[ix])
def valuta(y,z):
    return dict(stallo_ok=y['stallo']<=z['stallo']-21,ordinari_ok=y['ordinari']>=z['ordinari']+2.-1e-8,
        calo_ok=y['calo']>=z['calo']-1e-8,continui_ok=y['r36']>=z['r36']-1e-8,
        forti_ok=y['forti']>=z['forti']-1.e-8,numero_ok=y['numero']>=z['numero'],stallo82_ok=y['stallo82']<=z['stallo82'],dd82_ok=y['DD82']>=z['DD82']-1.e-8,cagr_ok=y['CAGR82']>=z['CAGR82']-1.e-8)

t=np.arange(82);period=(t>=24)&(t<60)
res=[];half=[];months=[];years=[];freq=[];common=[];cuts=[]
for m in ['TR','USA','EU']:
    with ExitStack() as stack:
        def ar(k,src='sim22i'):return stack.enter_context(np.load(f'{src}/{m}_{k}.npz'))
        nav=ar('nav');H=ar('nav','sim3');act=ar('azioni');orders=ar('ordini')
        d=nav['days'];mo=ar('mercato','sim8')['mo'];a,b=mo[24],mo[60]
        labels=np.array([date(i)[:7] for i in mo[:-1]])
        for g in G:
            hv=H[f'lungo_{g}_c1_H'][mo]
            strong=hv[1:]/hv[:-1]>=1.1;ord22=(t>=24)&(t<47)&~strong
            for sc in S:
                X={}
                for name in 'ZI':
                    key=f'lungo_{g}_{sc}_'+('P' if name=='I' else 'Z')
                    v=nav[key];r=np.diff(np.log(v[mo]))
                    y=X[name]=dict(area=m,scenario=sc,regola=name,**intervallo(v),n22=ord22.sum(),ordinari=ret(r[ord22]),n36=(period&~strong).sum(),
                         ord36=ret(r[period&~strong]),continui23=ret(r[24:47]),biennio=ret(r[24:48]),dic23=ret(r[47:48]),anno22=ret(r[24:36]),anno23=ret(r[36:48]),
                         anno24=ret(r[48:60]),r36=ret(r[period]),senza_dic23=ret(r[period&(t!=47)]),forti=ret(r[strong]),numero=(r[strong]>=np.log(1.1)-1e-12).sum(),
                         forti36=ret(r[period&strong]),n_forti36=(period&strong).sum(),numero36=(r[period&strong]>=np.log(1.1)-1e-12).sum())
                    if name=='Z':rz=r
                ck=valuta(y,X['Z']);y.update(ck,n_criteri=sum(ck.values()),sei=all(list(ck.values())[:6]),tutti=all(ck.values()))
                if g!='FULL':
                    half.append(dict(**y,conserva=ck['forti_ok'] and ck['numero_ok'],gruppo=g,d_ord22=y['ordinari']-X['Z']['ordinari'],
                              d_r36=y['r36']-X['Z']['r36'],d_stallo=y['stallo']-X['Z']['stallo'],d_stallo82=y['stallo82']-X['Z']['stallo82'],
                              d_CAGR=y['CAGR82']-X['Z']['CAGR82']))
                    continue
                o=orders[key]
                costo=np.add.reduceat(np.bincount(o['day'],o['fee'],minlength=len(v)),mo[:-1])
                y.update(finale=v[-1],CAGR=y['CAGR82'],MaxDD=y['DD82'],sopra10=y['numero'],n_forti=strong.sum(),ordini82=len(o),euro_o_usd82=o['fee'].sum(),
                    pausa_giorni=int(np.diff(d[np.r_[np.flatnonzero(eta(v)==0),len(v)-1]]).max()/np.timedelta64(1,'D')),
                    costo22=(100*costo/v[mo[:-1]])[ord22].sum(),costo82=(100*costo/v[mo[:-1]]).sum())
                res.append(y)
                meta=dict(area=m,scenario=sc,regola='I')
                for i in t:months.append(dict(**meta,mese=labels[i],I=100*np.expm1(r[i])))
                for i in range(0,82,12):years.append(dict(**meta,anno=2020+i//12,rendimento=ret(r[i:i+12])))
                for tag,mask in [('ordinari',ord22),('23',(t>=24)&(t<47)),('36',period),('82',t>=0)]:
                    one,d1=rimuovi(r,rz,mask,1);three,d3=rimuovi(r,rz,mask,3);sub=mask&(labels!='2024-03')
                    cuts.append(dict(**meta,periodo=tag,migliore=one,tre=three,delta=ret(r[mask])-ret(rz[mask]),
                             senza1=d1,senza3=d3,senza_marzo24=ret(r[sub])-ret(rz[sub])))
                z=act[key];tt=np.searchsorted(mo,z[:,1],'right')-1
                for tag,mask in [('36',(tt>=24)&(tt<60)),('82',tt>=0)]:
                    for state,select in [('calma',z[:,10]>0),('tutte',tt>=0)]:
                        u=z[mask&select,9]
                        if len(u):freq.append(dict(**meta,periodo=tag,stato=state,n=len(u),fermo=(u==0).sum(),meta=(u==.5).sum(),tutto=(u==1).sum(),media_pct=100*u.mean()))
                if sc[0]=='s':continue
                with np.load(f'sim22i/{m}_FULL_{sc}_fit.npz') as data:
                    z,st,y,q=[data[n] for n in ('z','st','y','azioni')]
                tt=np.searchsorted(mo,z[:,1],'right')-1
                for tag,mask in [('36',(tt>=24)&(tt<60)),('82',tt>=0)]:
                    j=mask&(st[:,0]>0)&np.isfinite(y[:,0]);u=q[j,0]
                    vals=np.c_[y[j,:2]*1.e4,np.zeros(len(u))]
                    ii=(2*u).astype(int);r0=vals[np.arange(len(u)),ii].mean()
                    avg=sum(vals[tt[j]//12==yr].mean(0)@np.bincount(ii[tt[j]//12==yr],minlength=3) for yr in np.unique(tt[j]//12))/len(u)
                    common.append(dict(**meta,periodo=tag,stato='calma',n=len(u),fermo_medio_pb=vals[:,0].mean(),meta_media_pb=vals[:,1].mean(),delta_netto_pb=r0,casuale=avg,sopra_caso=r0-avg))
for v,n in [(res,'quadro'),(months,'mensili'),(years,'annuali'),(cuts,'omissioni'),(freq,'frazioni'),(common,'comuni')]:write(v,n)
df=pd.DataFrame(half);df.to_csv('sim22i/stallo_panieri.csv',index=False,float_format='%.10g')
agg={**{k:'sum' for k in [*ck.keys(),'sei','tutti','conserva']},**{k:'median' for k in ['d_stallo82','d_CAGR','d_stallo','d_ord22','d_r36']}}
pan=pd.concat([df,df.assign(area='Totale')]).groupby(['area','scenario','regola']).agg(agg).reset_index()
write(pan,'panieri')
audit=pd.read_csv(out/'misure.csv').query("regola=='P'").set_index(['area','scenario'])
for r in res:
    z=audit.loc[r['area'],r['scenario']]
    for col,name in [('nove','n_criteri'),('ord22','ordinari'),('stallo36','stallo'),('stallo82','stallo82'),('CAGR','CAGR'),('MaxDD','MaxDD'),('rendimento36','r36')]:
        assert abs(z[col]-r[name])<1e-7
    row=pan[(pan.area==r['area'])&(pan.scenario==r['scenario'])].iloc[0]
    assert z.nove30==row.tutti and z.sei30==row.sei
print("I OK")
