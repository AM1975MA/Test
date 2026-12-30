"""Risultati continui, impatto marginale delle rotazioni, riscontri e confronti multipli F22."""
from contextlib import ExitStack
from pathlib import Path
import numpy as np,pandas as pd
from criteri import G,S,eta
from intervalli import bande
assert __debug__
out=Path('f22/risultati')
def save(x,k):pd.DataFrame(x).to_csv(out/(k+'.csv'),index=False,float_format='%.10g')
def total(x):return 100*np.expm1(x.sum())
def dd(v):return 100*(v/np.maximum.accumulate(v)-1).min()
def rate(v,t):return 100*((v[-1]/v[0])**(365.2425/((t[-1]-t[0])/np.timedelta64(1,'D')))-1)
def differenza(k,z,ok):
    d=np.flatnonzero(ok)
    u=d[np.argmax(k[d]-z[d])];sub=d[d!=u]
    return labels[u],total(k[sub])-total(z[sub])
def grid(x,r):
    a=[x[i]>r[i]+1.e-8 for i in ('ord22','ord47')]
    b=[x[i]>=r[i]-1.e-8 for i in ('forti','sopra10','CAGR','MaxDD')]
    c=[x[i]<=r[i] for i in ('stall_pre','pausa_giorni')]
    d=[x[i]<r[i]-1e-8 for i in ('costo22','costo82')]
    return a+b+c+d
regole='ZgpMBNFRTQPD';nuove='MBNFRTQP';t=np.arange(82)
aree=['TR','USA','EU']
ref=pd.read_csv('f22/audit/misure.csv').set_index(['area','scenario','regola'])
ref20=pd.read_csv('f20/audit/misure.csv').query("regola=='P'").copy()
ref20.regola=ref20.regola.str.lower()
ref=pd.concat([ref,ref20.set_index(['area','scenario','regola'])])
dfD=pd.read_csv('f22/audit/distanza/misure.csv').query("regola=='P'").copy()
dfD.regola='D'
ref=pd.concat([ref,dfD.set_index(['area','scenario','regola'])])
allruns=[];cal=[];annual=[];gr=[];serie={};control=[];fact=[];dep=[];detail=[]
for m in aree:

    with ExitStack() as st:
        def apri(f,n):return st.enter_context(np.load(f'{f}/{m}_{n}.npz'))
        H=apri('sim3','nav')
        nav={};orders={}
        for f,keys in [('sim13r','Z'),('sim17r','g'),('sim20','p'),('sim22',nuove),('sim22d','D')]:
            v,o=apri(f,'nav'),apri(f,'ordini')
            for k in keys:nav[k]=v;orders[k]=o
        days=H['days'];mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        labels=np.array([str(days[i])[:7] for i in mo[:-1]])
        for g in G:
            h=H[f'lungo_{g}_c1_H'][mo]
            strong=h[1:]/h[:-1]>=1.1
            r44=(~strong)&(t<47);r22=r44&(t>=24)
            masks=dict(periodo36=(t>=24)&(t<60),ord36=(t>=24)&(t<60)&~strong,anno24=(t>=48)&(t<60),ord22=r22,ord44=r44,intero=t>=0,continuo=(t>=24)&(t<47),forti=strong,senza26=t<72,dal24=t>=48)
            for sc in S:
                X={};R={}
                for k in regole:
                    kk=f'lungo_{g}_{sc}_{"P" if k in "pD" else k}';v=nav[k][kk];o=orders[k][kk]
                    r=R[k]=np.diff(np.log(v[mo]))
                    costi=np.add.reduceat(np.bincount(o['day'],o['fee'],minlength=len(v)),mo[:-1])
                    nn=np.add.reduceat(np.bincount(o['day'],minlength=len(v)),mo[:-1])
                    cost=100*costi/v[mo[:-1]]
                    picchi=np.r_[np.flatnonzero(v>=np.maximum.accumulate(v)),len(v)-1]
                    x=X[k]=dict(area=m,gruppo=g,scenario=sc,regola=k,n22=r22.sum(),n44=r44.sum(),n_forti=strong.sum(),
                      ord22=total(r[r22]),ord47=total(r[r44]),forti=total(r[strong]),sopra10=int((r[strong]>=np.log(1.1)-1e-12).sum()),
                      tutti23=total(r[24:47]),tutti47=total(r[:47]),anno24poi=total(r[48:]),finale=v[-1],CAGR=rate(v,days),CAGR_senza2026=rate(v[:mo[72]+1],days[:mo[72]+1]),ordinari_senza2026=total(r[(~strong)&(t<72)]),MaxDD=dd(v),
                      stallo82=(eta(v)[1:]>=63).sum(),stall_pre=(eta(v)[1:mo[48]+1]>=63).sum(),pausa_giorni=int(np.diff(days[picchi]).max()/np.timedelta64(1,'D')),
                      costo22=cost[r22].sum(),costo82=cost.sum(),euro_o_usd22=costi[r22].sum(),euro_o_usd82=costi.sum(),
                      ordini22=nn[r22].sum(),ordini82=len(o),stop22=o['stop'][r22[np.searchsorted(mo,o['day'],'right')-1]].sum())
                    if g=='FULL':
                        sh=nav[k][kk.replace('lungo','breve')]
                        x.update(ripartenza24=rate(sh,days[mo[48]:]),calo24=dd(sh))
                        for y in range(0,82,12):
                            a,b=mo[y],mo[min(y+12,82)]
                            annual.append(dict(area=m,regola=k,scenario=sc,anno=2020+y//12,mesi=min(12,82-y),rendimento=total(r[y:y+12]),
                                massimo_calo=dd(v[a:b+1]),finale=v[b],costi=costi[y:y+12].sum()))
                        z=ref.loc[(m,sc,k)]
                        for f in z.index:
                            if f not in x or pd.isna(z[f]):continue
                            assert np.isclose(z[f],x[f],atol=1.e-7,rtol=0),(m,sc,k,f)
                for k in regole:
                    x=X[k];z=X['Z']
                    for base in 'Zg':
                        ck=grid(x,X[base]);x['criteri_'+base]=sum(ck)
                        x['rapporto_'+base]=100*(100+x['forti'])/(100+X[base]['forti'])
                        if g=='FULL':
                            assert x['criteri_'+base]==ref.loc[(m,sc,k),'criteri_'+base]
                            for tag,mask in masks.items():
                                if k==base:continue
                                fav,delta=differenza(R[k],R[base],mask)
                                dep.append(dict(area=m,scenario=sc,regola=k,base=base,periodo=tag,mese=fav,delta=total(R[k][mask])-total(R[base][mask]),delta_senza=delta))
                        else:
                            gr.append(dict(area=m,scenario=sc,regola=k,gruppo=g,base=base,
                                  delta22=x['ord22']-X[base]['ord22'],dCAGR=x['CAGR']-X[base]['CAGR'],delta_forti=x['rapporto_'+base]-100,
                                  migliori=ck[0],forti=ck[2],numero=ck[3],salvi=ck[2] and ck[3],
                                  obiettivi=ck[0] and ck[2] and ck[3],costi=all(ck[-2:]),tutti=all(ck)))
                    if g=='FULL':allruns.append(x)
                    for tag,mask in masks.items():
                        if k in nuove and tag in ('ord22','ord44','intero','continuo','periodo36'):
                            for base in 'Zg':serie[m,sc,g,k,base,tag]=np.where(mask,100*(R[k]-R[base]),np.nan)
                if g=='FULL':
                    for i in t:
                        cal.append(dict(area=m,scenario=sc,mese=labels[i],forte=int(strong[i]),**{k:100*np.expm1(R[k][i]) for k in regole}))
                    for tag,mask in masks.items():
                        vals={k:total(R[k][mask]) for k in regole}
                        diffs={k+'_'+b:vals[k]-vals[b] for k,b in zip('MBNFRTQPPD','gMgNFRTQTP')}
                        fact.append(dict(area=m,scenario=sc,periodo=tag,**vals,**diffs,P_g=vals['P']-vals['g'],P_Z=vals['P']-vals['Z'],P_p=vals['P']-vals['p']))
    print(m,flush=True)
save(allruns,'quadro');save(fact,'fattori');save(annual,'annuali');save(dep,'dipendenza')
df=pd.DataFrame(cal)
for sc in S:save(df[df.scenario==sc],'mensili_'+sc)
a=pd.DataFrame(gr)
b=a.groupby(['area','scenario','regola','base']).agg({**{x:'sum' for x in ('migliori','forti','numero','salvi','obiettivi','costi','tutti')},**{x:'median' for x in ('delta22','dCAGR','delta_forti')}}).reset_index()
for row in b.itertuples():assert row.tutti==ref.loc[(row.area,row.scenario,row.regola),'tutti30_'+row.base]
save(b,'panieri')
a.to_csv('sim22/dettaglio_panieri.csv',index=False,float_format='%.10g')
save(a.groupby(['scenario','regola','base']).agg({**{x:'sum' for x in ('migliori','forti','numero','salvi','obiettivi','costi','tutti')},**{x:'median' for x in ('delta22','dCAGR','delta_forti')}}).reset_index(),'panieri90')
for sc in S:
    results=[]
    for tag in ('ord22','ord44','intero','continuo','periodo36'):
        cols=[];keys=[]
        for m in aree:
            for k in nuove:
                for base in 'Zg':
                    arr=np.stack([serie[m,sc,g,k,base,tag] for g in G])
                    means=np.nansum(arr[1:],0);n=np.isfinite(arr[1:]).sum(0)
                    means=np.divide(means,n,where=n>0,out=np.full_like(means,np.nan))
                    for v,desc in [(arr[0],'catalogo'),(means,'media30')]:
                        keys.append(dict(area=m,regola=k,base=base,gruppo=desc,periodo=tag))
                        cols.append(v)
        results.extend(bande(keys,cols).to_dict('records'))
    for k in ('catalogo','media30'):
        save([x for x in results if x['gruppo']==k],'bande_'+sc+'_'+k)
print('OK')
