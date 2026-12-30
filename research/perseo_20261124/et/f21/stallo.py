"""Stagnazione con massimi storici, azzerati, contributi e ipotesi su finestre mobili."""
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
from pathlib import Path
from criteri import G,S,eta
out=Path('f21/risultati')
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
    return dict(sedute=b-a,stallo=(tf>=63).sum(),stallo_azzerato=(local[1:]>=63).sum(),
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
        forti_ok=y['forti']>=z['forti']-1.e-8,numero_ok=y['numero']>=z['numero'])
rows=[];mesi=[];roll=[];halves=[];isolate=[];choices=[];seg=[]
names='ZgpSMFCTVAP';t=np.arange(82);period=(t>=24)&(t<60)
for m in sys.argv[1:] or ['TR','USA','EU']:
    with ExitStack() as stack:
        def ar(k,src='sim21'):return stack.enter_context(np.load(f'{src}/{m}_{k}.npz'))
        nav=ar('nav');old=ar('nav','sim20');H=ar('nav','sim3')
        sel=ar('scelte');stop=ar('stop');par=ar('parziali');plans=ar('piani')
        d=nav['days'];mo=ar('mercato','sim8')['mo'];a,b=mo[24],mo[60]
        labels=np.array([date(i)[:7] for i in mo[:-1]])
        for g in G:
            hv=H[f'lungo_{g}_c1_H'][mo]
            strong=hv[1:]/hv[:-1]>=1.1;ord22=(t>=24)&(t<47)&~strong
            for sc in S:
                X={};R={}
                for name in names:
                    key=f'lungo_{g}_{sc}_{name if name!="p" else "P"}'
                    v=(old if name=='p' else nav)[key];r=R[name]=np.diff(np.log(v[mo]))
                    y=X[name]=dict(area=m,scenario=sc,regola=name,**intervallo(v),n22=ord22.sum(),ordinari=ret(r[ord22]),n36=(period&~strong).sum(),
                         ord36=ret(r[period&~strong]),continui23=ret(r[24:47]),biennio=ret(r[24:48]),dic23=ret(r[47:48]),anno22=ret(r[24:36]),anno23=ret(r[36:48]),
                         anno24=ret(r[48:60]),r36=ret(r[period]),senza_dic23=ret(r[period&(t!=47)]),forti=ret(r[strong]),numero=(r[strong]>=np.log(1.1)-1e-12).sum(),
                         forti36=ret(r[period&strong]),n_forti36=(period&strong).sum(),numero36=(r[period&strong]>=np.log(1.1)-1e-12).sum())
                    if g!='FULL':continue
                    ed=eta(v);dd=100*(v/np.maximum.accumulate(v)-1)
                    for i in range(24,60):
                        sl=slice(mo[i]+1,mo[i+1]+1)
                        mesi.append(dict(area=m,scenario=sc,regola=name,mese=labels[i],forte=int(strong[i]),rendimento=100*np.expm1(r[i]),
                            base100=100*v[mo[i+1]]/v[a],sedute=mo[i+1]-mo[i],stallo=(ed[sl]>=63).sum(),eta_finale=ed[mo[i+1]],calo=dd[sl].min(),dd_finale=dd[mo[i+1]]))
                    for i in range(24,49):
                        roll.append(dict(area=m,scenario=sc,regola=name,inizio=labels[i],fine=labels[i+11],rendimento=ret(r[i:i+12]),
                                        stallo=(ed[mo[i]+1:mo[i+12]+1]>=63).sum()))
                    if name in 'SMFCTVAP':
                        st=stop[key];pa=par[key]
                        w=plans[f'{g}_c{sc[-1]}_{name}_w']
                        raw=plans[f'{g}_c{sc[-1]}_S_w']
                        for label,start,end in [('36',a,b),('23',a,mo[47]),('82',0,mo[-1])]:
                            sr=st[(st[:,1]>=start)&(st[:,1]<end)]
                            seg.append(dict(area=m,scenario=sc,regola=name,mesi=label,barriere=len(sr),solo_cumulativa=int(sr[:,-1].sum()),
                              vendite_parziali=((pa[:,1]>=start)&(pa[:,1]<end)).sum(),riduzione_piano=(w[start:end]<raw[start:end]).any(1).sum()))
                for name in names:
                    y=X[name];z=X['Z']
                    ck=valuta(y,z);y.update(ck,n_criteri=sum(ck.values()),tutti=all(ck.values()))
                    if g!='FULL':
                        halves.append(dict(**y,gruppo=g,d_stallo=y['stallo']-z['stallo'],d_ord22=y['ordinari']-z['ordinari'],
                              d_r36=y['r36']-z['r36'],d_calo=y['calo']-z['calo'],conserva=ck['forti_ok'] and ck['numero_ok']))
                    else:
                        rows.append(y)
                        for base in 'Zgp':
                            if name==base:continue
                            for desc,mask in [('ordinari',ord22),('23',(t>=24)&(t<47)),('36',period),('24',(t>=48)&(t<60))]:
                                r=R[name];rz=R[base]
                                uno,d1=rimuovi(r,rz,mask,1);tre,d3=rimuovi(r,rz,mask,3)
                                isolate.append(dict(area=m,scenario=sc,regola=name,base=base,periodo=desc,migliore=uno,tre=tre,
                                     delta=ret(r[mask])-ret(rz[mask]),senza1=d1,senza3=d3,meglio=((r-rz)[mask]>1.e-10).sum(),
                                     peggio=((r-rz)[mask]<-1.e-10).sum()))
            if g=='FULL':
                for sc in ['c1','c2']:
                    for i in t:
                        ch={'area':m,'scenario':sc,'mese':labels[i]}
                        for nm,opts in [('C','SMF'),('P','gSCTV'),('A','gSCTV')]:
                            prefix=f'{g}_{sc}_{nm}_';pick=sel[prefix+'pick']
                            ch[nm]=opts[pick[i]];ch['maturi']=sel[prefix+'nobs'][i]
                        choices.append(ch)
    print(m,flush=True)
write(rows,'stallo');write(roll,'mobili');write(isolate,'omissioni');write(choices,'selezione');write(seg,'interventi')
for sc in S:write([x for x in mesi if x['scenario']==sc],'percorso_'+sc)
df=pd.DataFrame(halves);df.to_csv('sim21/stallo_panieri.csv',index=False,float_format='%.10g')
agg={**{k:'sum' for k in [*ck.keys(),'tutti','conserva']},**{k:'median' for k in ['d_stallo','d_ord22','d_calo','d_r36']}}
write(pd.concat([df,df.assign(area='Totale')]).groupby(['area','scenario','regola']).agg(agg).reset_index(),'stallo_panieri')
print('OK')
