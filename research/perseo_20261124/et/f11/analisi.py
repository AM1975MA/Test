"""F11. Ricostruzione delle metriche del conto con gli stessi criteri di F10."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S,eta
from contextlib import ExitStack
from intervalli import bande
assert __debug__
L,A,B,U,O=map(Path,sys.argv[1:6]);O.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']
new=list('RABVDXYMPSQTUELNO')+['P0','S0']
spec=[(L,['H','I']),(A,['Z']),(B,['J','G','F']),(U,new)]
names=sum([li for _,li in spec],[])
pairs=[(k,'J') for k in new]+[(k,'R') for k in 'ABVDXYM']+[('M','Y'),('P','M'),('Q','T'),('Q','G'),('U','E'),('P','P0'),('S','S0')]+[('L',k) for k in 'NOUFZGH']
extra=['P1','E1','O1','QR','QD','QR63','QD63']
if len(sys.argv)>6:
    W,C=map(Path,sys.argv[6:8])
    spec.extend([(W,extra[:3]),(C,extra[3:])])
    names=names+extra
    pairs+=[('L','O1'),('U','E1'),('P','P1'),('P1','P0'),('E1','E'),('O1','O'),('QD','QR'),('QD63','QR63')]+[(a,b) for a in extra[3:] for b in ('Q','J')]
    new=new+extra
raw=[]
def save(df,name):
    df=pd.DataFrame(df)
    if len(sys.argv)>6:
        if 'prova' in df:
            df=df[df.prova.isin(extra)|df.base.isin(extra)]
            if name.startswith('bande_'):df=df[df.blocco==6]
        elif 'regola' in df:df=df[df.regola.isin(extra)]
        elif name=='mensili':df=df[['area','t','mese']+extra]
        else:return
        if not len(df):return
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
X={};mat={};anni=[];dett=[];forti=[];rec=[];trials=[];singoli=[];leaders=[];avv=[];dates=[]
for m in areas:
    known={};stats=[]
    with ExitStack() as st:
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
            for sc in S:
                V={k:known[k][f'lungo_{g}_{sc}_{k}'] for k in names}
                ref=V['H'];mask=ref[mo[1:]]/ref[mo[:-1]]>=1.1
                rf=np.diff(np.log(ref[mo]));yH=underwater(ref,days)
                a0,b0=[d.get_loc(yH[t]) for t in ['picco','ritorno_o_fine']]
                for k,v in V.items():
                    kk=f'lungo_{g}_{sc}_{k}'
                    x=stats.loc[kk].dropna().to_dict()
                    log=np.diff(np.log(v[mo]));mat[m,g,sc,k]=100*log
                    win=underwater(v,days)
                    assert abs(x['finale']-v[-1])<.00001
                    assert abs(x['MaxDD']-100*(v/np.maximum.accumulate(v)-1).min())<1.e-6
                    x.update(**win,sotto=100*np.mean(v[1:]<np.maximum.accumulate(v)[1:]),sotto63=int((eta(v)>=63).sum()),
                            pre_dic23=v[mo[47]],fine23=v[mo[48]],pre22=v[mo[36]],cagr47=100*((v[mo[47]]/v[0])**(365.2425/(d[mo[47]]-d[0]).days)-1),n_forti=mask.sum(),forti=agg(log[mask]),mancati=((log<rf-1.e-10)&mask).sum(),
                            altri=agg(log[~mask]),n_dimezzati=((log<np.log1p(np.expm1(rf)/2))&mask).sum())
                    if mask.any():x['rapporto_forti']=100*np.exp((log[mask]-rf[mask]).sum())
                    out=recupero(m,k,sc,v,days,a0,b0)
                    x.update(rec21=out['giorni_21'],da22=100*(v[mo[47]]/v[mo[24]]-1),anno21=100*(v[mo[24]]/v[mo[12]]-1))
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
                    x,h,z,i,j=[X[m,g,sc,l] for l in [k,'H','Z','I','J']]
                    cr=[x['pre_dic23']>j['pre_dic23']+1e-6,x['pre_dic23']>i['pre_dic23']+1e-6,
                        x['fine23']>j['fine23']+1e-6,x['da22']>z['da22']+1e-8,x['rec21']<j['rec21'],
                        x['CAGR']>=j['CAGR']-1e-8,x['MaxDD']>=j['MaxDD']-1e-8,x['dal2024']>=j['dal2024']-1e-8,
                        x['n_forti']>0 and x['forti']>=h['forti']-1e-8]
                    trials.append(dict(area=m,gruppo=g,scenario=sc,regola=k,
                         **dict(zip(['nov_J','nov_I','dic_J','da22_Z','rec21_J','intero_J','calo_J','dal2024_J','forti_H'],map(int,cr))),
                         soddisfatti=sum(cr),tutti=int(all(cr)),saldo47=x['pre_dic23'],saldo48=x['fine23'],CAGR=x['CAGR'],MaxDD=x['MaxDD'],dal2024=x['dal2024']))
                if sc=='c1':
                    if g=='FULL':
                        for j in range(82):
                            raw.append(dict(area=m,t=j,mese=mids[j],**{k:100*np.expm1(mat[m,g,sc,k][j]/100) for k in names}))
                if g=='FULL':
                    for i,j in pairs:
                        l0,l1=[mat[m,g,sc,k]/100 for k in [i,j]]
                        gap=l0-l1;best=gap.argmax();worst=gap.argmin()
                        def delta(t):
                            ok=np.delete(np.arange(82),t)
                            return 100*(np.exp(12*l0[ok].mean())-np.exp(12*l1[ok].mean()))
                        singoli.append(dict(area=m,scenario=sc,prova=i,base=j,delta_cagr=X[m,g,sc,i]['CAGR']-X[m,g,sc,j]['CAGR'],
                          migliore=mids[best],peggiore=mids[worst],senza_migliore=delta(best),senza_peggiore=delta(worst),senza_dic23=delta(47),senza_ultimo=delta(81)))
    save(monthly,'saldi_'+m);save(catalog,'catalogo_'+m)
    for k in ['decisioni','tagli','differenze']:
        df=pd.read_csv(U/f'{m}_{k}.csv')
        if k=='decisioni':
            for g,d1 in df.groupby('gruppo'):
                for sel in ['L','O','N']:
                    avv.append(dict(area=m,gruppo=g,regola=sel,liberi=int((d1.n>=12).sum()),piu_indice=int(d1.S.sum()),senza_nuovi=int(d1.S0.sum()),**d1[sel].value_counts().to_dict()))
        if 'gruppo' in df and k!='differenze':df=df.query("gruppo=='FULL'")
        save(df,k+'_'+m)
    print(m,len(X),flush=True)
save(anni,'anni');save(forti,'mesi_forti');save(rec,'recuperi');save(singoli,'dipendenza');save(pd.DataFrame(avv).fillna(0),'selettore')
save(raw,'mensili')
for sc in S:
    cols=[];keys=[];tables=[]
    for m in areas:
        for i,j in pairs:
            k=dict(area=m,scenario=sc,prova=i,base=j)
            d={};diff={}
            for v in ['fine23','cagr47','CAGR','MaxDD','inizio','DD_inizio','nel2023','dal2024','fino2025','Calmar','costi','ordini','pausa_giorni','sotto63','forti','pre_dic23','da22','rec21']:
                u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                d['delta_'+v]=u[0];d['med_'+v]=np.nanmedian(u[1:]);diff[v]=u
            c=diff['CAGR'][1:];dd=diff['MaxDD'][1:];dur=diff['pausa_giorni'][1:]
            d.update(nov_meglio=(diff['pre_dic23'][1:]>1e-6).sum(),dic_meglio=(diff['fine23'][1:]>1e-6).sum(),vittorie=(c>1e-8).sum(),pari=(abs(c)<=1e-8).sum(),entrambi=((c>1e-8)&(dd>=-1e-8)).sum(),
                 vittorie_inizio=(diff['inizio'][1:]>1e-8).sum(),meno_stallo=(dur<0).sum(),forti_salvi=(diff['forti'][1:]>=-1e-8).sum(),piu_cagr_e_meno_stallo=((c>1e-8)&(dur<0)).sum())
            tables.append({**k,**d})
            vals=np.stack([mat[m,g,sc,i]-mat[m,g,sc,j] for g in G])
            for group,x in [('catalogo',vals[0]),('meta',vals[1:].mean(0))]:
                cols.append(x);keys.append(dict(**k,gruppo=group))
    save(tables,'confronti_'+sc)
    save([q for q in trials if q['scenario']==sc],'criteri_'+sc)
    for n in (82,47):
        save(bande(keys,[x[:n] for x in cols],12),'bande_'+sc+'_'+str(n))
    print(sc,len(tables),'confronti',len(cols),'serie')
