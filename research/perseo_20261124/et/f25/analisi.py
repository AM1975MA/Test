"""Risultati economici esterni, diagnostica delle cinque regole e bande descrittive."""
from pathlib import Path
import pandas as pd,numpy as np,sys
sys.path.insert(0,'f23')
from criteri import G,S,eta
Q=Path('f25/risultati');V=Path('sim25')
def save(rows,name,root=Q):
    pd.DataFrame(rows).to_csv(root/(name+'.csv'),index=False,float_format='%.11g')
def pct(x):return 100*np.expm1(x.sum())
def calc(y,o,lab):
    r=np.diff(np.log(y[mo]));et=eta(y);dd=100*(y/np.maximum.accumulate(y)-1)
    k=o['day'].astype(int);cost=o['fee']
    rec=dict(**lab,finale=y[-1],totale=pct(r),CAGR=100*np.expm1(r.sum()*365.2425/((days[-1]-days[0])/np.timedelta64(1,'D'))),
             MaxDD=dd.min(),stallo82=(et>=63).sum(),attesa_max=et.max(),
             n_ord=ordinary.sum(),ordinari=pct(r[ordinary]),r36=pct(r[triennio]),DD36=dd[mo[24]+1:mo[60]+1].min(),
             stallo36=(et[mo[24]+1:mo[60]+1]>=63).sum(),biennio=pct(r[24:48]),prima2024=pct(r[:48]),dal2024=pct(r[48:]),
             n_forti=strong.sum(),numero=(r[strong]>=np.log(1.1)-1e-12).sum(),forti=pct(r[strong]),altri=pct(r[~strong]),
             costi=cost.sum(),costi_norm=100*(cost/y[mo[np.searchsorted(mo,k,side='right')-1]]).sum(),
             eseguiti=len(o),stop=o['stop'].sum(),distinti=np.unique(o['id'][o['qty']>0]).size)
    if lab['gruppo']=='FULL':
        for i in range(0,82,12):
            b=min(82,i+12);sl=slice(mo[i]+1,mo[b]+1);ok=(k>=mo[i])&(k<mo[b])
            anni.append(dict(**lab,anno=2020+i//12,mesi=b-i,rendimento=pct(r[i:b]),saldo=y[mo[b]],stallo=(et[sl]>=63).sum(),costi=cost[ok].sum()))
        for i in range(82):
            sl=slice(mo[i]+1,mo[i+1]+1);ok=(k>=mo[i])&(k<mo[i+1])
            mesi.append(dict(**lab,mese=labels[i],forte=int(strong[i]),ordinario=int(ordinary[i]),rendimento=100*np.expm1(r[i]),
                             saldo=y[mo[i+1]],stallo=(et[sl]>=63).sum(),costi=cost[ok].sum()))
    return rec,r
def confronto(x,base):
    tests={key:int(direction*(x[key]-base[key])>=thr-1.e-8) for key,direction,thr in [
                  ('stallo36',-1,21),('ordinari',1,2),('DD36',1,0),('r36',1,0),('forti',1,0),('numero',1,0),
                  ('stallo82',-1,0),('MaxDD',1,0),('CAGR',1,0)]}
    return dict(**{k+'_ok':v for k,v in tests.items()},n_test=sum(tests.values()),tutti=int(all(tests.values())),saldo_meglio=int(x['finale']>base['finale']+1e-5),pari=int(abs(x['finale']-base['finale'])<=1e-5))
rng=np.random.default_rng(20261212);diffs={}
allrows=[];mesi=[];anni=[];bands=[];om=[];check=[];local=[];rami=[];signals=[]
t=np.arange(82);triennio=(t>=24)&(t<60)
for m in ('TR','USA','EU'):
    P=V/m
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo']
    labels=[str(days[h])[:7] for h in mo[:-1]]
    data=pd.read_csv(P/'diagnosi.csv')
    if m=='TR':
        with np.load(P/'stallo.npz') as r:alt=dict(r)
    for g in G:
        dg=data[data.gruppo==g]
        sig=dict(area=m,gruppo=g,date=len(dg),candidati=dg.candidati.sum(),osservati=dg.osservati.sum(),
            IC_A=dg.IC_A.mean(),IC_B=dg.IC_B.mean(),riduzione_MSE=100*(1-dg.MSE_B.sum()/dg.MSE_media.sum()))
        for direz in ['su','giu']:
            for ctrl in ['storico','vol']:
                k='brier_'+direz+'_'
                sig[k+ctrl]=100*(1-dg[k+'modello'].sum()/dg[k+ctrl].sum())
        for pref in ['A','B','vol','tutti','su']:
            for tag in ['giu','su','r']:
                k=pref+'_'+tag;sig[k]=100*dg[k].mean()
        signals.append(sig)
        check.append(pd.read_csv(P/(g+'_audit.csv')))
        for (sc,lab),x in pd.read_csv(P/(g+'_scelte.csv')).groupby(['scenario','conto']):
            u=x[x.scelto!=x.b];v=x[x.margine.notna()]
            local.append(dict(area=m,gruppo=g,scenario=sc,conto=lab,confronti=len(x),proposte=(x.C!=x.b).sum(),
                scelte=len(u),permanenze=(u.scelto==u.a).sum(),altre=(u.scelto!=u.a).sum(),n_margini=len(v),
                rinunce=len(v)-(v.margine>0).sum(),max_margine_pb=1e4*v.margine.max(),media_pb=1e4*v.margine.mean(),
                veto_rho=x.veto_rho.sum(),veto_su=x.veto_su.sum(),riesami=u.riesami.sum(),uscite=(u.fine=='riesame').sum(),
                sedute=u.sedute.mean(),**{'scelte'+str(k):(u.durata==k).sum() for k in (5,10,21)}))
        with np.load(P/(g+'_conti.npz')) as z:
            for sc,x in pd.read_csv(P/(g+'_rami.csv')).groupby('scenario'):
                u=x[x.stima==1]
                hist=z[sc+'_storie']
                assert hist.shape==(len(x),4,27)
                np.testing.assert_array_equal(hist[:,0],z[sc+'_O'][x.k.to_numpy()[:,None]+np.arange(27)])
                np.testing.assert_allclose((hist[:,1:,-1]-hist[:,:1,-1])/hist[:,:1,0],x[['val5','val10','val21']],atol=1.e-12)
                assert ((x.ultimo<0)|(x.ultimo+5<=mo[np.searchsorted(mo,x.h,side='right')-1])).all()
                rec=dict(area=m,gruppo=g,scenario=sc,occasioni=len(x),mature=len(u),interventi_E=(u.sceltaE!=0).sum())
                for k in ['5','10','21','D','E']:
                    b=u['val'+k]*10000
                    rec.update({'media_pb_'+k:b.mean(),'mediana_pb_'+k:b.median(),'migliori_'+k:(b>1.e-7).sum(),
                                'peggiori_'+k:(b< -1.e-7).sum()})
                    if k.isdecimal():rec.update({'scelto_D_'+k:(u.sceltaD==int(k)).sum(),'vita_'+k:u['vita'+k].mean()})
                rami.append(rec)
            strong=np.diff(np.log(z['H'][mo]))>=np.log(1.1)-1e-12
            ordinary=(t>=24)&(t<47)&~strong
            if m=='TR' and g=='FULL':assert strong.sum()==13 and ordinary.sum()==22
            for sc in S:
                res={};lr={}
                for name in 'OZABCDE'+('gG' if g=='FULL' else '')+('LSP' if m=='TR' and g=='FULL' else ''):
                    cod=sc+'_'+name;ar=alt if name in 'LSP' else z
                    lab=dict(area=m,gruppo=g,scenario=sc,conto=name)
                    row,r=calc(ar[cod],ar[cod+'_ord'],lab)
                    res[name]=row;lr[name]=r;row['residui']=pct(r[~(ordinary|strong)])
                    row.update(confronto(row,res['g' if name=='G' else 'O']))
                    allrows.append(row)
                    if name in 'ABCDE':diffs[m,sc,g,name]=1e4*(r-lr['O'])
                if g!='FULL':continue
                for name in lr:
                    if name in 'Og':continue
                    ctrl='g' if name=='G' else 'O'
                    for label,mask in [('82',t>=0),('36',triennio),('ord',ordinary),('forti',strong)]:
                        ix=np.flatnonzero(mask);diff=lr[name]-lr[ctrl]
                        ix=ix[np.argsort(-diff[ix],kind='stable')]
                        keys=dict(area=m,scenario=sc,conto=name,base=ctrl,periodo=label)
                        om.append(dict(**keys,delta=pct(lr[name][ix])-pct(lr[ctrl][ix]),tolti=' '.join(labels[i] for i in ix[:3]) if np.any(diff[ix]) else '',
                                   senza3=pct(lr[name][ix[3:]])-pct(lr[ctrl][ix[3:]])))
    print(m,'ok',flush=True)
for sc in S:
    scores=[];tags=[]
    for m in ['TR','USA','EU']:
        for lab in 'ABCDE':
            for cat in ['FULL','medie30']:
                tags.append(dict(area=m,scenario=sc,conto=lab,gruppo=cat))
                scores.append(diffs[m,sc,'FULL',lab] if cat=='FULL' else np.mean([diffs[m,sc,g,lab] for g in G[1:]],axis=0))
    for mask in [t>=0,triennio]:
        a=np.stack(scores,axis=1)[mask];n=len(a);avg=a.mean(0)
        for block in (3,6,12):
            idx=(rng.integers(0,n,(12000,(n+block-1)//block))[:,:,None]+np.arange(block))%n
            idx=idx.reshape(12000,-1)[:,:n]
            weights=np.bincount((idx+n*np.arange(12000)[:,None]).ravel(),minlength=12000*n).reshape(12000,n)/n
            samples=weights@a;se=samples.std(0,ddof=1);ok=se>1.e-10
            q=np.quantile(np.max(np.abs((samples[:,ok]-avg[ok])/se[ok]),axis=1),.95)
            for i,tag in enumerate(tags):
                bands.append(dict(**tag,periodo=n,blocco=block,media_log_pb=avg[i],critico=q,se=se[i],variabile=int(ok[i]),
                                 basso=avg[i]-q*se[i],alto=avg[i]+q*se[i]))
a=pd.DataFrame(allrows);act=pd.DataFrame(local);aud=pd.concat(check,ignore_index=True);pairs=pd.DataFrame(rami)
assert len(aud)==2628 and len(a)==2640 and len(pairs)==186
assert aud.errore_max.max()<1e-7 and not aud.duplicated(['area','gruppo','scenario','conto']).any()
tests=['stallo36_ok','ordinari_ok','DD36_ok','r36_ok','forti_ok','numero_ok','stallo82_ok','MaxDD_ok','CAGR_ok','tutti','saldo_meglio','pari']
halves=a[a.gruppo!='FULL'].groupby(['area','scenario','conto'])[tests].sum().reset_index()
summary=aud.groupby(['area','scenario']).agg(conti=('conto','size'),saldi=('saldi','sum'),eseguiti=('ordini','sum'),
   massimo_errore=('errore_max','max'),attese=('attese_dati','sum'),cassa_min=('cassa_min','min'),margine_min=('margine_min','min')).reset_index()
for data,name in [(a[a.gruppo=='FULL'],'conti'),(anni,'anni'),(bands,'bande'),(om,'omissioni'),
    (act[act.gruppo=='FULL'],'decisioni'),(halves,'panieri'),(pairs[pairs.gruppo=='FULL'],'rami'),
    (summary,'verifiche'),(signals,'segnale')]:save(data,name)
for data,name in [(a,'tutti'),(act,'azioni'),(aud,'audit'),(pairs,'rami')]:save(data,name,V)
for sc,x in pd.DataFrame(mesi).groupby('scenario'):save(x,'mensili_'+sc)
print(summary.sum(numeric_only=True))
