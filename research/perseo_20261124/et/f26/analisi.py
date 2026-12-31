"""Risultati economici esterni, diagnostica delle cinque regole e bande descrittive."""
from pathlib import Path
import pandas as pd,numpy as np,sys
sys.path.insert(0,'f23')
from criteri import G,S,eta
Q=Path('f26/risultati');V=Path('sim26')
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
    for g in G:
        lab=dict(area=m,gruppo=g)
        check.extend([pd.read_csv(P/(g+tag+'.csv')) for tag in ['_audit','_check']])
        local.extend(pd.read_csv(P/(g+'_decisioni.csv')).to_dict('records'))
        local.extend(pd.read_csv(P/(g+'_supp.csv')).to_dict('records'))
        raw=pd.read_csv(P/(g+'_scelte.csv'))
        one,two=[raw[raw.osservatore==s] for s in ('c1','c2')]
        a=one[one.scelto!=one.proposto];b=two[two.scelto!=two.proposto]
        joined=a.merge(b,on=['h','proposto'],suffixes=('_1','_2'))
        info=dict(**lab,ingressi=len(one),classifiche1=sum(one.motivo=='graduatoria'),uniformi=sum(one.motivo=='stima_uniforme'),
            classifiche2=sum(two.motivo=='graduatoria'),cambi1=len(a),cambi2=len(b),comuni=len(joined),
            stesso_1_2=sum(joined.scelto_1==joined.scelto_2),classifiche_stabili=0,stesso_primo=0,confermate=0,uguali_B_D=0)
        if len(a):
            info.update(classifiche_stabili=a.accordo.count() if 'accordo' in a else 0,
                        stesso_primo=a.accordo.sum() if 'accordo' in a else 0,
                        confermate=(a.D!=a.proposto).sum(),uguali_B_D=(a.D==a.scelto).sum(),
                        jaccard=a.jaccard.mean() if 'jaccard' in a else np.nan,profilo_minimo=a.minimo.mean() if 'minimo' in a else np.nan)
        with np.load(P/(g+'_liste.npz')) as z:
            info.update(idonei=(z['c1_ammessi']>0).sum(),classificati=(z['c1_classificati']>0).sum(),
                        controlli=int(z['c1_verifiche']+z['c2_verifiche']))
        signals.append(info)
        with np.load(P/(g+'_conti.npz')) as z,np.load(P/(g+'_extra.npz')) as alt:
            h=z['h'];conv=z['convalida'];pred=z['pred'];ready=np.isfinite(pred).all(1);scelte=z['scelte']
            assert ((conv[:,2]<0)|(conv[:,2]+5<=mo[:-1])).all()
            assert np.array_equal(conv[:,0],np.sum(h[:,None]+28<=mo[:-1],axis=0))
            assert np.array_equal(ready,conv[np.searchsorted(mo,h,'right')-1,0]>=12)
            for l,sc in enumerate(['c1','c2']):
                v=z[sc+'_O'];k=h+1+l;ok=k+21<len(v);hist=z[sc+'_rami']
                np.testing.assert_array_equal(hist[:,0],v[k[ok,None]+np.arange(22)])
                y=z['y'][:,2*l:2*l+2]
                np.testing.assert_allclose((hist[:,1:,-1]-hist[:,:1,-1])/hist[:,:1,0],y[ok],atol=1.e-12)
                for subset,mask in [('tutte',ok),('stallo',ok&(eta(v)[h-1]>=63)),('stima_in_stallo',ok&(eta(v)[h-1]>=63)&ready)]:
                    u=y[mask];act=scelte[mask];r=dict(**lab,scenario=sc,gruppo_date=subset,date=len(u),
                        pronte=ready[mask].sum(),sceglie_B=(act=='B').sum(),sceglie_D=(act=='D').sum(),
                        segni_opposti=((u[:,0]*u[:,1])<0).sum(),concordi=(np.abs(u[:,0]-u[:,1])<1e-10).sum())
                    for i,key in enumerate('BDE'):
                        b=10000*(u[:,i] if i<2 else np.select([act=='B',act=='D'],[u[:,0],u[:,1]],default=0.))
                        r.update({key+'_media_pb':b.mean() if len(b) else np.nan,key+'_migliori':sum(b>1.e-7),key+'_peggiori':sum(b< -1.e-7)})
                    rami.append(r)
            strong=np.diff(np.log(z['H'][mo]))>=np.log(1.1)-1e-12
            ordinary=(t>=24)&(t<47)&~strong
            if m=='TR' and g=='FULL':assert strong.sum()==13 and ordinary.sum()==22
            for sc in S:
                res={};lr={}
                for name in 'OZLABCDEFRX'+('JK' if m=='TR' and g=='FULL' and sc=='c2' else ''):
                    cod=sc+'_'+name;ar=alt if name in 'RXJK' else z
                    lab=dict(area=m,gruppo=g,scenario=sc,conto=name)
                    row,r=calc(ar[cod],ar[cod+'_ord'],lab)
                    res[name]=row;lr[name]=r;row['residui']=pct(r[~(ordinary|strong)])
                    row.update(confronto(row,res['O']))
                    allrows.append(row)
                    if name in 'ABCDE':diffs[m,sc,g,name]=1e4*(r-lr['O'])
                if g!='FULL':continue
                for name in lr:
                    if name in 'Og':continue
                    ctrl='O'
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
assert len(aud)==4094 and len(a)==4094 and len(pairs)==558
assert aud.errore_max.max()<1e-7 and not aud.duplicated(['area','gruppo','scenario','conto']).any()
tests=['stallo36_ok','ordinari_ok','DD36_ok','r36_ok','forti_ok','numero_ok','stallo82_ok','MaxDD_ok','CAGR_ok','tutti','saldo_meglio','pari']
halves=a[a.gruppo!='FULL'].groupby(['area','scenario','conto'])[tests].sum().reset_index()
summary=aud.groupby(['area','scenario']).agg(conti=('conto','size'),saldi=('saldi','sum'),eseguiti=('ordini','sum'),
   massimo_errore=('errore_max','max'),cassa_min=('cassa_min','min'),margine_min=('margine_min','min')).reset_index()
for data,name in [(a[a.gruppo=='FULL'],'conti'),(anni,'anni'),(bands,'bande'),(om,'omissioni'),
    (act[act.gruppo=='FULL'],'decisioni'),(halves,'panieri'),(pairs[pairs.gruppo=='FULL'],'rami'),
    (summary,'verifiche'),(signals,'segnale')]:save(data,name)
for data,name in [(a,'tutti'),(act,'azioni'),(aud,'audit'),(pairs,'rami')]:save(data,name,V)
for sc,x in pd.DataFrame(mesi).groupby('scenario'):save(x,'mensili_'+sc)
print(summary.sum(numeric_only=True))
