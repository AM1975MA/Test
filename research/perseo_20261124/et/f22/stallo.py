"""Stagnazione con massimi storici, azzerati, contributi e ipotesi su finestre mobili."""
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
from pathlib import Path
from criteri import G,S,eta
out=Path('f22/risultati')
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
rows=[];mesi=[];roll=[];halves=[];isolate=[];choices=[];seg=[]
names='ZgpMBNFRTQPD';t=np.arange(82);period=(t>=24)&(t<60)
for m in sys.argv[1:] or ['TR','USA','EU']:
    with ExitStack() as stack:
        def ar(k,src='sim22'):return stack.enter_context(np.load(f'{src}/{m}_{k}.npz'))
        nav=ar('nav');old=ar('nav','sim20');extra=ar('nav','sim22d');H=ar('nav','sim3')
        
        d=nav['days'];mo=ar('mercato','sim8')['mo'];a,b=mo[24],mo[60]
        labels=np.array([date(i)[:7] for i in mo[:-1]])
        for g in G:
            hv=H[f'lungo_{g}_c1_H'][mo]
            strong=hv[1:]/hv[:-1]>=1.1;ord22=(t>=24)&(t<47)&~strong
            for sc in S:
                X={};R={}
                for name in names:
                    key=f'lungo_{g}_{sc}_{name if name not in "pD" else "P"}'
                    v=(old if name=='p' else extra if name=='D' else nav)[key];r=R[name]=np.diff(np.log(v[mo]))
                    y=X[name]=dict(area=m,scenario=sc,regola=name,**intervallo(v),n22=ord22.sum(),ordinari=ret(r[ord22]),n36=(period&~strong).sum(),
                         ord36=ret(r[period&~strong]),continui23=ret(r[24:47]),biennio=ret(r[24:48]),dic23=ret(r[47:48]),anno22=ret(r[24:36]),anno23=ret(r[36:48]),
                         anno24=ret(r[48:60]),r36=ret(r[period]),senza_dic23=ret(r[period&(t!=47)]),forti=ret(r[strong]),numero=(r[strong]>=np.log(1.1)-1e-12).sum(),
                         forti36=ret(r[period&strong]),n_forti36=(period&strong).sum(),numero36=(r[period&strong]>=np.log(1.1)-1e-12).sum())
                    if g!='FULL':continue
                    ed=eta(v);dd=100*(v/np.maximum.accumulate(v)-1)
                    for i in range(82):
                        sl=slice(mo[i]+1,mo[i+1]+1)
                        mesi.append(dict(area=m,scenario=sc,regola=name,mese=labels[i],forte=int(strong[i]),rendimento=100*np.expm1(r[i]),
                            indice82=100*v[mo[i+1]]/v[0],base100=100*v[mo[i+1]]/v[a],sedute=mo[i+1]-mo[i],stallo=(ed[sl]>=63).sum(),eta_finale=ed[mo[i+1]],calo=dd[sl].min(),dd_finale=dd[mo[i+1]]))
                    for i in range(71):
                        roll.append(dict(area=m,scenario=sc,regola=name,inizio=labels[i],fine=labels[i+11],rendimento=ret(r[i:i+12]),
                                        stallo=(ed[mo[i]+1:mo[i+12]+1]>=63).sum()))
                for name in names:
                    y=X[name];z=X['Z']
                    ck=valuta(y,z);y.update(ck,sei=all(list(ck.values())[:6]),n_criteri=sum(ck.values()),tutti=all(ck.values()))
                    if g!='FULL':
                        halves.append(dict(**y,gruppo=g,d_stallo=y['stallo']-z['stallo'],d_ord22=y['ordinari']-z['ordinari'],
                              d_stallo82=y['stallo82']-z['stallo82'],d_CAGR=y['CAGR82']-z['CAGR82'],d_r36=y['r36']-z['r36'],d_calo=y['calo']-z['calo'],conserva=ck['forti_ok'] and ck['numero_ok']))
                    else:
                        rows.append(y)
                        for base in 'Zgp':
                            if name==base:continue
                            for desc,mask in [('ordinari',ord22),('23',(t>=24)&(t<47)),('36',period),('24',(t>=48)&(t<60)),('82',t>=0)]:
                                r=R[name];rz=R[base]
                                uno,d1=rimuovi(r,rz,mask,1);tre,d3=rimuovi(r,rz,mask,3)
                                isolate.append(dict(area=m,scenario=sc,regola=name,base=base,periodo=desc,migliore=uno,tre=tre,
                                     delta=ret(r[mask])-ret(rz[mask]),senza1=d1,senza3=d3,meglio=((r-rz)[mask]>1.e-10).sum(),
                                     peggio=((r-rz)[mask]<-1.e-10).sum()))
    print(m,flush=True)
write(rows,'stallo');write(roll,'mobili');write(isolate,'omissioni')
for sc in S:write([x for x in mesi if x['scenario']==sc],'percorso_'+sc)
df=pd.DataFrame(halves);df.to_csv('sim22/stallo_panieri.csv',index=False,float_format='%.10g')
agg={**{k:'sum' for k in [*ck.keys(),'sei','tutti','conserva']},**{k:'median' for k in ['d_stallo82','d_CAGR','d_stallo','d_ord22','d_calo','d_r36']}}
write(pd.concat([df,df.assign(area='Totale')]).groupby(['area','scenario','regola']).agg(agg).reset_index(),'stallo_panieri')
print('OK')
