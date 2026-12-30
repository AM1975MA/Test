"""Risultati economici esterni, diagnostica delle cinque regole e bande descrittive."""
from pathlib import Path
import pandas as pd,numpy as np,sys
sys.path.insert(0,'f23')
from criteri import G,S,eta
Q=Path('f24/risultati');V=Path('sim24')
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
def diagnostica(m,g,df):
    for (sc,lab),x in df.groupby(['scenario','conto']):
        rows=x[x.motivo=='confronto']
        u=rows[rows.scelto!=rows.b];a=u[u.scelto==u.a];b=u[u.scelto!=u.a]
        both=u.dropna(subset=['vantaggio1','vantaggio2'])
        rec=dict(area=m,gruppo=g,scenario=sc,conto=lab,proposte=len(x),confronti=len(rows),
             scelte=len(u),permanenze=len(a),altre=len(b),originali=len(x)-len(u),
             osservabili=u.vantaggio_scelto.count(),migliori=(u.vantaggio_scelto>0).sum(),
             netto_pp=u.vantaggio_scelto.mean(),stima1_pp=100*u.stima1.mean(),
             rim_n=a.vantaggio_scelto.count(),rim_ok=(a.vantaggio_scelto>0).sum(),rim_media=a.vantaggio_scelto.mean(),
             alt_n=b.vantaggio_scelto.count(),alt_ok=(b.vantaggio_scelto>0).sum(),alt_media=b.vantaggio_scelto.mean(),
             alt_pred=100*b.stima1.mean(),paia=len(both),segno_invertito=(both.vantaggio1*both.vantaggio2<0).sum())
        if lab=='R':
            t0=rows[rows.b!=rows.suggerito]
            rec.update(suggerite=len(t0),senza_storia=(t0.n_date<8).sum(),respinte=(t0.n_date>=8).sum()-len(u))
        if g=='FULL' and lab=='E':
            for j,l in zip('BCDE','ABCD'):
                changed=rows[rows[j]!=rows[l]];gain=changed['vantaggio_'+j]-changed['vantaggio_'+l]
                veto.append(dict(area=m,scenario=sc,passaggio=l+'-'+j,stati=len(rows),modifiche=len(changed),valide=gain.count(),
                       migliora=(gain>0).sum(),delta_pp=gain.mean(),mediana_pp=gain.median()))
            for kind,z in [('tutte',rows),('permanenza',a),('alternativa',b)]:
                for point in ['A','B','C','D','E']:
                    changed=z[z[point]!=z.b];gain=changed['vantaggio_'+point]
                    comuni.append(dict(area=m,scenario=sc,sottoinsieme=kind,regola=point,n=len(z),modifiche=len(changed),
                           valide=gain.count(),migliora=(gain>0).sum(),delta_pp=gain.mean(),mediana_pp=gain.median()))
        local.append(rec)
def bande(r,lab):
    n=len(r)
    for block in (3,6,12):
        if (block,n) not in cache:
            ii=rng.integers(0,n,(12000,(n+block-1)//block))
            cache[block,n]=((ii[:,:,None]+np.arange(block))%n).reshape(12000,-1)[:,:n]
        x=10000*r[cache[block,n]].mean(1)
        low,high=np.quantile(x,[.025,.975])
        bands.append(dict(**lab,blocco=block,media_log_pb=10000*r.mean(),basso=low,alto=high))
rng=np.random.default_rng(20261212);cache={}
allrows=[];mesi=[];anni=[];bands=[];om=[];check=[];local=[];veto=[];comuni=[];signals=[]
t=np.arange(82);triennio=(t>=24)&(t<60)
for m in ('TR','USA','EU'):
    P=V/m
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo']
    labels=[str(days[h])[:7] for h in mo[:-1]]
    data=pd.read_csv(P/'diagnosi.csv')
    for g in G:
        dg=data[data.gruppo==g]
        signals.append(dict(area=m,gruppo=g,date=len(dg),candidati=dg.candidati.sum(),osservati=dg.osservati.sum(),
                   IC=dg.IC.mean(),riduzione_MSE=100*(1-dg.mse.sum()/dg.mse_zero.sum()),
                   riduzione_Brier=100*(1-dg.Brier.sum()/dg.Brier_base.sum()),
                   forti_alti=100*dg.forti_alti.sum()/dg.alti.sum(),forti=100*dg.frequenza.mean(),
                   primo_pp=100*dg.primo.mean(),primi_validi=dg.primo.count()))
        dfs=[];audits=[]
        for suf in ('','_R'):
            dfs.append(pd.read_csv(P/(g+suf+'_scelte.csv')))
            audits.append(pd.read_csv(P/(g+suf+'_audit.csv')))
        diagnostica(m,g,pd.concat(dfs,ignore_index=True))
        au=pd.concat(audits,ignore_index=True);check.append(au)
        with np.load(P/(g+'_conti.npz')) as z,np.load(P/(g+'_R.npz')) as q:
            strong=np.diff(np.log(z['H'][mo]))>=np.log(1.1)-1e-12
            ordinary=(t>=24)&(t<47)&~strong
            if m=='TR' and g=='FULL':assert strong.sum()==13 and ordinary.sum()==22
            for sc in S:
                res={};lr={}
                for name in ('OZABCDEgGR' if g=='FULL' else 'OZABCDER'):
                    cod=sc+'_'+name;ar=q if name=='R' else z
                    lab=dict(area=m,gruppo=g,scenario=sc,conto=name)
                    row,r=calc(ar[cod],ar[cod+'_ord'],lab)
                    res[name]=row;lr[name]=r
                    row.update(confronto(row,res['g' if name=='G' else 'O']))
                    allrows.append(row)
                if g!='FULL':continue
                if m=='TR':
                    with np.load('simtr/'+sc+'.npz') as prev:
                        np.testing.assert_array_equal(prev['E'],z[sc+'_O'])
                        lab=dict(area=m,gruppo=g,scenario=sc,conto='L')
                        row,r=calc(prev['EL'],prev['ordini_EL'],lab)
                        row.update(confronto(row,res['O']));allrows.append(row)
                for name,ctrl in [('A','O'),('B','O'),('C','O'),('D','O'),('E','O'),('R','O'),('R','E'),('G','g')]:
                    for label,mask in [('82',t>=0),('36',triennio),('ord',ordinary)]:
                        ix=np.flatnonzero(mask);diff=lr[name]-lr[ctrl]
                        ix=ix[np.argsort(-diff[ix],kind='stable')]
                        keys=dict(area=m,scenario=sc,conto=name,base=ctrl,periodo=label)
                        om.append(dict(**keys,delta=pct(lr[name][ix])-pct(lr[ctrl][ix]),tolti=' '.join(labels[i] for i in ix[:3]),
                                   senza3=pct(lr[name][ix[3:]])-pct(lr[ctrl][ix[3:]])))
                        if len(ix)>=24:bande(diff[mask],keys)
    print(m,'ok',flush=True)
a=pd.DataFrame(allrows);act=pd.DataFrame(local);aud=pd.concat(check,ignore_index=True)
assert len(aud)==3*4*(10+30*8)==3000 and len(a)==len(aud)+4
assert aud.errore_max.max()<1e-7 and not aud.duplicated(['area','gruppo','scenario','conto']).any()
tests=['stallo36_ok','ordinari_ok','DD36_ok','r36_ok','forti_ok','numero_ok','stallo82_ok','MaxDD_ok','CAGR_ok','tutti','saldo_meglio','pari']
halves=a[a.gruppo!='FULL'].groupby(['area','scenario','conto'])[tests].sum().reset_index()
summary=aud.groupby(['area','scenario']).agg(conti=('conto','size'),saldi=('saldi','sum'),eseguiti=('ordini','sum'),
   massimo_errore=('errore_max','max'),attese=('attese_dati','sum'),cassa_min=('cassa_min','min'),margine_min=('margine_min','min')).reset_index()
for data,name in [(a[a.gruppo=='FULL'],'conti'),(mesi,'mesi'),(anni,'anni'),(bands,'bande'),(om,'omissioni'),
    (act[act.gruppo=='FULL'],'decisioni'),(halves,'panieri'),(veto,'passaggi'),(comuni,'stati_comuni'),
    (summary,'verifiche'),(signals,'segnale')]:save(data,name)
for data,name in [(a,'tutti'),(act,'azioni'),(aud,'audit')]:save(data,name,V)
print(summary.sum(numeric_only=True))
for sc,x in pd.read_csv(Q/'mesi.csv').groupby('scenario'):save(x,'mensili_'+sc)
