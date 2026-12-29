"""F09. Confronti predefiniti e diagnostica della durata dei recuperi."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S,eta
from contextlib import ExitStack
assert __debug__
L,F,A,B,U=map(Path,sys.argv[1:6])
U.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']
spec=[(L,['L','I']),(F,['H','R','D','HR','HD','A']),(A,['B','HB','HM','HU','P','Q','Z','Y','X']),(B,['T','W'])]
names=sum([li for _,li in spec],[])
pairs=[('Z',k) for k in ['H','L','Y','X']]+[('P','H'),('Q','L'),('B','R')]+[('HB',k) for k in ['HR','HD','HM','HU']]
ext=[('T','H'),('T','Z')]+[('W',k) for k in ['H','Z','T','L']]
def save(df,name):
    pd.DataFrame(df).to_csv(U/(name+'.csv'),index=False,float_format='%.10g')
def underwater(y,days):
    ix=np.r_[np.flatnonzero(y>=np.maximum.accumulate(y)),len(y)-1]
    d=(np.diff(days[ix])/np.timedelta64(1,'D')).astype(int);r=d.argmax()
    p,q=ix[r],ix[r+1]
    return dict(pausa_giorni=d[r],picco=days[p],ritorno_o_fine=days[q],recuperato=y[q]>=y[p],perdita=100*(y[p:q+1].min()/y[p]-1))
def agg(x):return 100*np.expm1(x.sum()) if len(x) else np.nan
def criteria(x,h):
    return [x['pausa_giorni']<h['pausa_giorni'],x['inizio']>h['inizio']+1e-8,x['CAGR']>=h['CAGR']-1e-8,
            x['dal2024']>=h['dal2024']-1e-8,x['MaxDD']>=h['MaxDD']-1e-8,x['n_forti']==0 or x['forti']>=h['forti']-1e-8]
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
                            pre_dic23=v[mo[47]],n_forti=mask.sum(),forti=agg(log[mask]),mancati=((log<rf-1.e-10)&mask).sum(),
                            altri=agg(log[~mask]),n_dimezzati=((log<np.log1p(np.expm1(rf)/2))&mask).sum())
                    if mask.any():x['rapporto_forti']=100*np.exp((log[mask]-rf[mask]).sum())
                    X[m,g,sc,k]=x
                    if g!='FULL':continue
                    short=stats.loc[f'breve_{g}_{sc}_{k}']
                    catalog.append(dict(**x,nuovo24=short.CAGR,nuovoDD=short.MaxDD))
                    rec.append(recupero(m,k,sc,v,days,a0,b0))
                    if sc=='c1':
                        monthly.append(dict(regola=k,**{str(days[u])[:10]:v[u] for u in mo}))
                        for t in np.flatnonzero(mask):
                            forti.append(dict(area=m,regola=k,mese=mids[t],rendimento=100*np.expm1(log[t]),EJ=100*np.expm1(rf[t]),delta=100*(np.exp(log[t])-np.exp(rf[t]))))
                    for t in range(0,82,12):
                        aa,bb=mo[t],mo[min(82,t+12)];v0=v[aa:bb+1]
                        anni.append(dict(area=m,scenario=sc,regola=k,anno=2020+t//12,saldo=v0[-1],rendimento=100*(v0[-1]/v0[0]-1),calo=100*(v0/np.maximum.accumulate(v0)-1).min()))
                for k in ['L','P','Q','Z','Y','X','T','W','HB']:
                    x,h=[X[m,g,sc,i] for i in [k,'H']]
                    cr=criteria(x,h)
                    trials.append(dict(area=m,gruppo=g,scenario=sc,regola=k,**dict(zip(['pausa','inizio','intero','dal2024','calo','forti'],map(int,cr))),soddisfatti=sum(cr),tutti=int(all(cr))))
                if g=='FULL':
                    for i,j in pairs+ext:
                        l0,l1=[mat[m,g,sc,k]/100 for k in [i,j]]
                        gap=l0-l1;best=gap.argmax();worst=gap.argmin()
                        def delta(t):
                            ok=np.delete(np.arange(82),t)
                            return 100*(np.exp(12*l0[ok].mean())-np.exp(12*l1[ok].mean()))
                        singoli.append(dict(area=m,scenario=sc,prova=i,base=j,delta_cagr=X[m,g,sc,i]['CAGR']-X[m,g,sc,j]['CAGR'],
                          migliore=mids[best],peggiore=mids[worst],senza_migliore=delta(best),senza_peggiore=delta(worst),senza_dic23=delta(47),senza_ultimo=delta(81)))
    save(monthly,'saldi_'+m);save(catalog,'catalogo_'+m)
    for k in ['differenze','interventi','apprendimento','decisioni','tagli']:
        df=pd.read_csv(A/f'{m}_{k}.csv')
        if k=='decisioni':
            df=df.merge(pd.read_csv(B/f'{m}_{k}.csv'),on=['area','gruppo','t','giorno'],validate='one_to_one')
            for g,dg in df.groupby('gruppo',sort=False):
                avv.append(dict(area=m,gruppo=g,mesi=len(dg),stallo=dg.stallo.sum(),relativo=dg.stallo_relativo.sum(),doppio=dg.doppio.sum(),
                          **{k+'_'+v:int((dg[k]==v).sum()) for k in 'ZYX' for v in 'HLPQ'},libere=int((dg.n>=12).sum()),attesa=dg.attesa.min()))
        if k=='tagli':df=pd.concat([df,pd.read_csv(B/f'{m}_{k}.csv')],ignore_index=True)
        if 'gruppo' in df:df=df[df.gruppo=='FULL']
        save(df,k+'_'+m)
    z=pd.read_csv(A/f'{m}_pronostici.csv')
    for g,dg in z.groupby('gruppo',sort=False):
        a=dg.pivot(index='t',columns='regola',values='lordo').dropna()
        for k in a:
            y=a[k]-a.R
            leaders.append(dict(area=m,gruppo=g,regola=k,date=len(y),lordo=a[k].mean(),differenza=y.mean(),vittorie=(y>1e-8).sum(),pari=(abs(y)<=1e-8).sum(),
                             IC=dg[(dg.regola==k)&dg.t.isin(a.index)].IC.mean()))
    save(z[z.gruppo=='FULL'],'coppie_'+m)
    print(m,len(X),flush=True)
save(anni,'anni');save(forti,'mesi_forti');save(rec,'recuperi');save(trials,'criteri');save(singoli,'dipendenza');save(leaders,'graduatorie');save(avv,'selettore')
def freq(n,b):
    rng=np.random.default_rng(29092026)
    starts=rng.integers(n,size=(10000,(n+b-1)//b))
    ix=((starts[:,:,None]+np.arange(b))%n).reshape(len(starts),-1)[:,:n]
    f=np.zeros((10000,n))
    np.add.at(f,(np.arange(len(f))[:,None],ix),1.)
    assert (f.sum(1)==n).all()
    return f
freqs={(n,b):freq(n,b) for n in (82,72) for b in (3,6,12)}
for sc in S:
    cols=[];keys=[];tables=[]
    for m in areas:
        for i,j in pairs+ext:
            k=dict(area=m,scenario=sc,prova=i,base=j)
            d={};diff={}
            for v in ['CAGR','MaxDD','inizio','DD_inizio','nel2023','dal2024','fino2025','Calmar','costi','ordini','pausa_giorni','sotto63','forti','pre_dic23']:
                u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                d['delta_'+v]=u[0];d['med_'+v]=np.nanmedian(u[1:]);diff[v]=u
            c=diff['CAGR'][1:];dd=diff['MaxDD'][1:];dur=diff['pausa_giorni'][1:]
            d.update(vittorie=(c>1e-8).sum(),pari=(abs(c)<=1e-8).sum(),entrambi=((c>1e-8)&(dd>=-1e-8)).sum(),
                 vittorie_inizio=(diff['inizio'][1:]>1e-8).sum(),meno_stallo=(dur<0).sum(),forti_salvi=(diff['forti'][1:]>=-1e-8).sum(),piu_cagr_e_meno_stallo=((c>1e-8)&(dur<0)).sum())
            tables.append({**k,**d})
            vals=np.stack([mat[m,g,sc,i]-mat[m,g,sc,j] for g in G])
            for group,x in [('catalogo',vals[0]),('meta',vals[1:].mean(0))]:
                cols.append(x);keys.append(dict(**k,gruppo=group))
    save(tables,'confronti_'+sc)
    arr=np.stack(cols,axis=1)
    assert arr.shape==(82,102)
    for tipo in ['piano','completo']:
        ii=np.array([(r['prova'],r['base']) in pairs or tipo=='completo' for r in keys])
        ix=np.flatnonzero(ii)
        assert len(ix)==dict(piano=66,completo=102)[tipo]
        bands=[]
        for n in [82,72]:
            v=arr[:n,ii];estimate=12*v.mean(0)
            for b in (3,6,12):
                ys=(freqs[n,b]@v)*(12/n)
                sd=ys.std(0,ddof=1);ok=sd>1e-10
                mx=(abs((ys[:,ok]-estimate[ok])/sd[ok])).max(1)
                crit=np.quantile(mx,.95,method='higher')
                for t,q in enumerate(ix):
                    z=crit*sd[t] if ok[t] else np.nan
                    bands.append(dict(**keys[q],mesi=n,blocco=b,famiglia=len(ix),attivi=int(ok.sum()),log_annuo=estimate[t],se=sd[t],critico=crit,basso=estimate[t]-z,alto=estimate[t]+z,p_maxT=(1+(mx>=abs(estimate[t]/sd[t])).sum())/10001 if ok[t] else np.nan))
        save(bands,'bande_'+tipo+'_'+sc)
    print(sc,len(tables),'confronti',len(cols),'serie')
