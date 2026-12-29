"""F17. Ricostruzione delle metriche del conto con gli stessi criteri di F10."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S,eta
from contextlib import ExitStack
from intervalli import bande
assert __debug__
L,B,U,R,B14,U14,W,O=map(Path,sys.argv[1:9]);O.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']
from segnali import SC,NUOVE
new=NUOVE
spec=[(L,['H','I']),(B,['T','Q']),(U,['F']),(R,['J','K','Z']),(U14,['U']),(Path(sys.argv[9]),['h']),(W,new)]
names=sum([li for _,li in spec],[])
assert len(names)==len(set(names))
pairs=[(k,'Z') for k in new+['h']]+[('P',k) for k in 'hFIUNC']+[('C','N'),('S','M'),('B','A'),('D','B'),('V','D'),('X','V'),('Y','X'),('Y','S')]
masks={};ind=np.arange(82)
raw=[]
def save(df,name):
    df=pd.DataFrame(df)
    df.to_csv(O/(name+'.csv'),index=False,float_format='%.10g')
def underwater(y,days):
    ix=np.r_[np.flatnonzero(y>=np.maximum.accumulate(y)),len(y)-1]
    d=(np.diff(days[ix])/np.timedelta64(1,'D')).astype(int);r=d.argmax()
    p,q=ix[r],ix[r+1]
    return dict(pausa_giorni=d[r],picco=days[p],ritorno_o_fine=days[q],recuperato=y[q]>=y[p],perdita=100*(y[p:q+1].min()/y[p]-1))
def agg(x):return 100*np.expm1(x.sum()) if len(x) else np.nan
def recupero(m,k,sc,y,days,p,q):
    above=y>=y[p]
    hits=np.where(above & (np.arange(len(days))>p))[0]
    out=dict(area=m,regola=k,scenario=sc,picco_H=days[p],saldo_picco=y[p],al_ritorno_H=y[q],durante=(above[p+1:q]).sum())
    for r in [1,5,21]:
        ok=np.flatnonzero(np.convolve(above[p+1:].astype(int),np.ones(r,int),'valid')==r) if len(y)-p-1>=r else []
        out['inizio_'+str(r)]=str(days[p+1+ok[0]])[:10] if len(ok) else ''
        out['giorni_'+str(r)]=int((days[p+1+ok[0]]-days[p])/np.timedelta64(1,'D')) if len(ok) else np.nan
    if len(hits):
        f=hits[0];b=np.where(~above[f:])[0]
        out.update(prima_sopra=100*(y[f]/y[p]-1),prima_durata=int(b[0]) if len(b) else len(y)-f)
    return out
charges={};X={};mat={};anni=[];dett=[];forti=[];rec=[];trials=[];singoli=[];leaders=[];avv=[];dates=[]
for m in areas:
    known={};stats=[]
    with ExitStack() as st:
        navord={k:st.enter_context(np.load(folder/f'{m}_ordini.npz')) for folder,k in [(R,'Z'),(W,'prova')]}
        def commissioni(kk,v,fonte):
            o=navord[fonte][kk];fee=np.bincount(o['day'].astype(int),o['fee'],minlength=len(days))
            n=np.bincount(o['day'].astype(int),minlength=len(days))
            return np.add.reduceat(fee,mo[:-1]),np.add.reduceat(n,mo[:-1])

        for folder,li in spec:
            a=st.enter_context(np.load(folder/f'{m}_nav.npz'))
            df=pd.read_csv(folder/f'{m}_esiti.csv')
            if known:np.testing.assert_array_equal(days,a['days'])
            days=a['days']
            stats.append(df[df.regola.isin(li)])
            for k in li:known[k]=a
        stats=pd.concat(stats,ignore_index=True).set_index('chiave')
        assert stats.index.is_unique
        d=pd.DatetimeIndex(days)
        mo=np.flatnonzero(~d.to_period('M').duplicated())
        assert len(mo)==83
        mids=np.array(d[mo[:-1]].to_period('M').astype(str))
        monthly=[];catalog=[]
        for g in G:
            H=known['H'][f'lungo_{g}_c1_H']
            mask=H[mo[1:]]/H[mo[:-1]]>=1.1;masks[m,g]=mask
            if m=='TR' and g=='FULL':assert mask[:47].sum()==3 and mask.sum()==13
            yH=underwater(H,days)
            for sc in S:
                V={k:known[k][f'lungo_{g}_{sc}_{k}'] for k in names}
                ref=V['H']
                rf=np.diff(np.log(ref[mo]))
                a0,b0=[d.get_loc(yH[t]) for t in ['picco','ritorno_o_fine']]
                for k,v in V.items():
                    kk=f'lungo_{g}_{sc}_{k}'
                    x=stats.loc[kk].dropna().to_dict()
                    log=np.diff(np.log(v[mo]));mat[m,g,sc,k]=100*log
                    win=underwater(v,days)
                    assert abs(x['finale']-v[-1])<.00001
                    assert abs(x['MaxDD']-100*(v/np.maximum.accumulate(v)-1).min())<1.e-6
                    x.update(**win,stall_pre=int((eta(v)[1:mo[48]+1]>=63).sum()),sotto=100*np.mean(v[1:]<np.maximum.accumulate(v)[1:]),sotto63=int((eta(v)>=63).sum()),
                            pre_dic23=v[mo[47]],fine23=v[mo[48]],pre22=v[mo[36]],cagr47=100*((v[mo[47]]/v[0])**(365.2425/(d[mo[47]]-d[0]).days)-1),n_forti=mask.sum(),forti=agg(log[mask]),mancati=((log<rf-1.e-10)&mask).sum(),
                            altri=agg(log[~mask]),n_dimezzati=((log<np.log1p(np.expm1(rf)/2))&mask).sum())
                    x.update(n_ord47=int((~mask[:47]).sum()),n_forti47=mask[:47].sum(),
                             ord47=agg(log[(~mask)&(ind<47)]),ordi_post=agg(log[(~mask)&(ind>=47)]),forti47=agg(log[mask&(ind<47)]),
                             forti_post=agg(log[mask&(ind>=47)]),min_forte=100*np.expm1(log[mask].min()) if mask.any() else np.nan,
                             sopra10=int((log[mask]>=np.log1p(.1)-1e-12).sum()),ord22=agg(log[(~mask)&(ind>=24)&(ind<47)]),n_ord22=int(((~mask)&(ind>=24)&(ind<47)).sum()))
                    if m=='TR' and g=='FULL' and sc=='c1' and k=='F':
                        assert abs(x['ord47']-3.252010579)<1.e-7 and abs(v[-1]-94922.66251)<1.e-4
                    if mask.any():x['rapporto_forti']=100*np.exp((log[mask]-rf[mask]).sum())
                    out=recupero(m,k,sc,v,days,a0,b0)
                    x.update(rec21=out['giorni_21'],da22=100*(v[mo[47]]/v[mo[24]]-1),anno21=100*(v[mo[24]]/v[mo[12]]-1))
                    if k in new+['Z']:
                        cash,nn=commissioni(kk,v,'Z' if k=='Z' else 'prova')
                        charge=100*cash/v[mo[:-1]];crit=(~mask)&(ind>=24)&(ind<47)
                        assert abs(cash.sum()-x['costi'])<1e-5 and nn.sum()==x['ordini']
                        x.update(costo22=charge[crit].sum(),costo82=charge.sum(),valuta22=cash[crit].sum(),num22=nn[crit].sum(),
                            costo44=charge[(~mask)&(ind<47)].sum(),costo_forti=charge[mask].sum())
                        charges[m,g,sc,k]=charge
                    X[m,g,sc,k]=x
                    if g!='FULL':continue
                    short=stats.loc[f'breve_{g}_{sc}_{k}']
                    catalog.append(dict(**x,nuovo24=short.CAGR,nuovoDD=short.MaxDD))
                    rec.append(out)
                    if sc=='c1':
                        monthly.append(dict(regola=k,**{str(days[u])[:10]:v[u] for u in mo}))
                        for t in np.flatnonzero(mask):
                            forti.append(dict(area=m,regola=k,mese=mids[t],rendimento=100*np.expm1(log[t]),EJ=100*np.expm1(rf[t]),delta=100*(np.exp(log[t])-np.exp(rf[t]))))
                    for t in range(0,82,12):
                        aa,bb=mo[t],mo[min(82,t+12)];v0=v[aa:bb+1]
                        anni.append(dict(area=m,scenario=sc,regola=k,anno=2020+t//12,saldo=v0[-1],rendimento=100*(v0[-1]/v0[0]-1),calo=100*(v0/np.maximum.accumulate(v0)-1).min()))
                for k in new:
                    x,f,z=[X[m,g,sc,l] for l in [k,'F','Z']]
                    cr=[x['ord22']>z['ord22']+1e-8,x['ord47']>z['ord47']+1e-8,
                        x['forti']>=z['forti']-1e-8,x['sopra10']>=z['sopra10'],
                        x['CAGR']>=z['CAGR']-1e-8,x['MaxDD']>=z['MaxDD']-1.e-8,
                        x['pausa_giorni']<=z['pausa_giorni'],x['stall_pre']<=z['stall_pre']]
                    savings=[x[t]<z[t]-1e-8 for t in ('costo22','costo82')]
                    trials.append(dict(area=m,gruppo=g,scenario=sc,regola=k,
                         costo22_Z=int(savings[0]),costo82_Z=int(savings[1]),entrambi_costi=int(all(savings)),
                         superati10=sum(cr+savings),tutti10=int(all(cr+savings)),
                         risparmio22=z['costo22']-x['costo22'],risparmio82=z['costo82']-x['costo82'],
                         delta_22=x['ord22']-z['ord22'],delta_47=x['ord47']-z['ord47'],
                         rapporto_forti_Z=100*(x['forti']+100)/(z['forti']+100),
                         **dict(zip(['ord22_Z','ord47_Z','forti_Z','soglia_Z','cagr_Z','calo_Z','pausa_Z','stallo_Z'],map(int,cr))),
                         ord_pos=int(x['ord22']>0),forti_F=int(x['forti']>=f['forti']-1e-8),
                         soddisfatti=sum(cr),tutti=int(all(cr)),ord22=x['ord22'],ord47=x['ord47'],CAGR=x['CAGR'],MaxDD=x['MaxDD'],forti=x['forti']))
                if sc=='c1':
                    if g=='FULL':
                        for j in range(82):
                            raw.append(dict(area=m,t=j,mese=mids[j],forte=int(mask[j]),**{k:100*np.expm1(mat[m,g,sc,k][j]/100) for k in names}))
                if g=='FULL':
                    for i,j in pairs:
                        l0,l1=[mat[m,g,sc,k]/100 for k in [i,j]]
                        gap=l0-l1;best=gap.argmax();worst=gap.argmin()
                        o47=np.flatnonzero((~mask)&(ind<47));mx=o47[gap[o47].argmax()]
                        rem=o47[o47!=mx];o22=o47[o47>=24];my=o22[gap[o22].argmax()];rem2=o22[o22!=my]
                        def delta(t):
                            ok=np.delete(np.arange(82),t)
                            return 100*(np.exp(12*l0[ok].mean())-np.exp(12*l1[ok].mean()))
                        singoli.append(dict(area=m,scenario=sc,prova=i,base=j,delta_cagr=X[m,g,sc,i]['CAGR']-X[m,g,sc,j]['CAGR'],
                          migliore_ord22=mids[my],senza_ord22=agg(l0[rem2])-agg(l1[rem2]),migliore_ord47=mids[mx],senza_ord47=agg(l0[rem])-agg(l1[rem]),migliore=mids[best],peggiore=mids[worst],senza_migliore=delta(best),senza_peggiore=delta(worst),senza_dic23=delta(47),senza_ultimo=delta(81)))
    save(monthly,'saldi_'+m);save(catalog,'catalogo_'+m)
    for k in ['decisioni','tagli','differenze']:
        df=pd.read_csv(W/f'{m}_{k}.csv')
        if k=='decisioni':
            for g,d1 in df.groupby('gruppo'):
                for sel in SC:
                    avv.append(dict(area=m,gruppo=g,regola=sel,liberi=int(((d1.n>=12)&(d1.forti>=2)).sum()),**d1[sel].value_counts().to_dict()))
        if 'gruppo' in df and k!='differenze':df=df.query("gruppo=='FULL'")
        save(df,k+'_'+m)
    print(m,len(X),flush=True)
save(anni,'anni');save(forti,'mesi_forti');save(rec,'recuperi');save(singoli,'dipendenza');
if avv:save(pd.DataFrame(avv).fillna(0),'selettore')
save(raw,'mensili')
for sc in S:
    cols=[];keys=[];tables=[];ordcols=[]
    for m in areas:
        for i,j in pairs:
            k=dict(area=m,scenario=sc,prova=i,base=j)
            d={};diff={}
            for v in ['fine23','cagr47','CAGR','MaxDD','inizio','DD_inizio','nel2023','dal2024','fino2025','Calmar','costi','ordini','pausa_giorni','sotto63','forti','pre_dic23','da22','rec21','stall_pre','ord47','forti47','altri','ordi_post','ord22']:
                u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                d['delta_'+v]=u[0];d['med_'+v]=np.nanmedian(u[1:]);diff[v]=u
            c=diff['CAGR'][1:];dd=diff['MaxDD'][1:];dur=diff['pausa_giorni'][1:]
            d.update(nov_meglio=(diff['pre_dic23'][1:]>1e-6).sum(),dic_meglio=(diff['fine23'][1:]>1e-6).sum(),vittorie=(c>1e-8).sum(),pari=(abs(c)<=1e-8).sum(),entrambi=((c>1e-8)&(dd>=-1e-8)).sum(),
                 vittorie_inizio=(diff['inizio'][1:]>1e-8).sum(),meno_stallo=(dur<0).sum(),meno_stallo_pre=(diff['stall_pre'][1:]<0).sum(),piu_22=(diff['da22'][1:]>1e-8).sum(),forti_salvi=(diff['forti'][1:]>=-1e-8).sum(),piu_cagr_e_meno_stallo=((c>1e-8)&(dur<0)).sum())
            o=diff['ord47'][1:]>1e-8;f0=diff['forti'][1:]>=-1e-8;fz=diff['forti47'][1:]>=-1e-8
            a=diff['ord22'][1:]>1e-8
            d.update(migliora_ord22=a.sum(),ord22_forti=(a&f0).sum(),ord22_47_forti=(a&o&f0).sum(),migliora_ord=o.sum(),ord_pari=(abs(diff['ord47'][1:])<=1.e-8).sum(),ord_forti=(o&f0).sum(),ord_forti_entrambi=(o&f0&fz).sum(),ord_cagr_forti=(o&f0&(c>=-1e-8)).sum(),
                ord_post=(diff['ordi_post'][1:]>1.e-8).sum())
            tables.append({**k,**d})
            vals=np.stack([mat[m,g,sc,i]-mat[m,g,sc,j] for g in G])
            ordm=np.where(np.stack([masks[m,g] for g in G]),np.nan,vals)
            for group,x,y in [('catalogo',vals[0],ordm[0]),('meta',vals[1:].mean(0),pd.DataFrame(ordm[1:]).mean(0).to_numpy())]:
                cols.append(x);ordcols.append(y);keys.append(dict(**k,gruppo=group))
    save(tables,'confronti_'+sc)
    save([q for q in trials if q['scenario']==sc],'criteri_'+sc)
    for n,li,tag in [(23,[x[24:47] for x in ordcols],'ord22'),(47,ordcols,'ord47'),(82,ordcols,'ord82'),(82,cols,'tutti')]:
        save(bande(keys,[x[:n] for x in li],1),'bande_'+sc+'_'+tag)
    print(sc,len(tables),'confronti',len(cols),'serie',flush=True)

# Bande separate sulle commissioni in percentuale del capitale a inizio mese.
for sc in S:
    keys=[];cs=[];co=[]
    for m in areas:
        for i in new:
            vals=np.stack([charges[m,g,sc,'Z']-charges[m,g,sc,i] for g in G])
            ordm=np.where(np.stack([masks[m,g] for g in G]),np.nan,vals)
            for group,x,y in [('catalogo',vals[0],ordm[0]),('meta',vals[1:].mean(0),pd.DataFrame(ordm[1:]).mean(0).to_numpy())]:
                cs.append(x);co.append(y[24:47]);keys.append(dict(area=m,scenario=sc,prova=i,base='Z',gruppo=group))
    for label,series in [('costi22',co),('costi82',cs)]:
        save(bande(keys,series),'bande_'+sc+'_'+label)
