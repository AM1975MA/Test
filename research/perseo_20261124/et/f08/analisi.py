"""F08. Argomenti directory di F08, F08B, F07 e risultati aggregati."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
P,B,L,U=map(Path,sys.argv[1:5])
U.mkdir(parents=True,exist_ok=True)
areas='TR USA EU'.split()
S='c1 c2 s1 s2'.split()
G=['FULL']+[f'{j:02}{side}' for j in range(1,16) for side in 'AB']
models=list('RDGCA')
names=['H']+models+['H'+k for k in models]+['L','V','K']
pairs=[(x,'R') for x in 'DGCA']+[(x,'HR') for x in ['HD','HG','HC','HA']]+[(x,'H') for x in ['R','A','HR','HA','L']]+[('HA','L')]+[(x,j) for x in 'VK' for j in ['H','L']]
def save(df,name):
    pd.DataFrame(df).to_csv(U/(name+'.csv'),index=False,float_format='%.10g')
def underwater(y,days):
    ix=np.r_[np.flatnonzero(y>=np.maximum.accumulate(y)),len(y)-1]
    d=(np.diff(days[ix])/np.timedelta64(1,'D')).astype(int);r=d.argmax()
    p,q=ix[r],ix[r+1]
    return dict(pausa_giorni=d[r],picco=days[p],ritorno_o_fine=days[q],recuperato=y[q]>=y[p],perdita=100*(y[p:q+1].min()/y[p]-1))
X={};mat={};anni=[];pause=[];errori=[];esiti=[];cut=[];scelte=[];ranks=[];delta=[];guard=[];stat=[];roc=[]
for m in areas:
    e=pd.read_csv(P/f'{m}_esiti.csv')
    b=pd.read_csv(B/f'{m}_esiti.csv')
    l=pd.read_csv(L/f'{m}_esiti.csv')
    for k,j in [('H',e),('L',l)]:
        keys=['CAGR','MaxDD','ordini','finale','costi']
        np.testing.assert_array_equal(b[b.regola==k].sort_values('chiave')[keys].values,j[j.regola==k].sort_values('chiave')[keys].values)
    e=pd.concat([e,b[b.regola!='H'][e.columns]],ignore_index=True)
    assert e.chiave.nunique()==len(e)==1792
    save(e[e.gruppo=='FULL'],'cataloghi_'+m)
    for r in e[e.periodo=='lungo'].to_dict('records'):X[m,r['gruppo'],r['scenario'],r['regola']]=r
    cut.extend([pd.read_csv(P/f'{m}_tagli.csv'),pd.read_csv(B/f'{m}_tagli.csv')])
    dec=pd.read_csv(B/f'{m}_decisioni.csv')
    p=pd.read_csv(P/f'{m}_pronostici.csv')
    a=pd.read_csv(P/f'{m}_interventi.csv')
    r=p.query("gruppo=='FULL'").merge(a.query("gruppo=='FULL'"),on=['area','gruppo','t','giorno','modello'],validate='one_to_one')
    save(r,'selezioni_'+m)
    for g in G:
        pp=p[p.gruppo==g]
        cp=pp.pivot(index='t',columns='modello',values='coppia')
        common=cp.dropna().index
        mature=pp[(pp.modello=='A')&(pp.validi>=6)].t
        for period,ix in [('tutte',common),('mature',common.intersection(mature)),('inizio',common[common<36]),('dal2024',common[common>=48])]:
            for model in models:
                d=pp[(pp.modello==model)&pp.t.isin(ix)]
                da=cp.loc[ix,model]-cp.loc[ix,'R']
                row=dict(area=m,gruppo=g,periodo=period,modello=model,date=len(d),scarto=da.mean(),vittorie=(da>1e-8).sum(),pari=(abs(da)<=1e-8).sum(),
                    **d[['IC','qualita','coppia','primo','secondo','eff','var_coef','cambio','diversa_R']].mean().to_dict())
                ranks.append(row)
        for k in models:
            aa=a[(a.gruppo==g)&(a.modello==k)]
            stat.append(dict(area=m,gruppo=g,regola='H'+k,date=len(aa),interventi=(aa.sostituzioni>0).sum(),giorni=aa.giorni_piano.sum(),
                         giorni_modificati=aa.sostituzioni.sum(),peso_medio=aa.quota_rimpiazzata.sum()/aa.giorni_piano.sum()))
    monthly=[]
    with np.load(P/f'{m}_nav.npz') as z,np.load(B/f'{m}_nav.npz') as zb,np.load(L/f'{m}_nav.npz') as zl:
        days=z['days']
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        assert len(mo)==83
        for g in G:
            for sc in S:
                for x in names:
                    which=zb if x in ['V','K'] else (zl if x=='L' else z)
                    y=which[f'lungo_{g}_{sc}_{x}']
                    mat[m,g,sc,x]=100*np.diff(np.log(y[mo]))
                    if g!='FULL':continue
                    k=dict(area=m,scenario=sc,regola=x)
                    pause.append({**k,**underwater(y,days)})
                    if sc=='c1':
                        monthly.append(dict(regola=x,**{str(days[mo[t+1]])[:10]:y[mo[t+1]] for t in range(82)}))
                    for t in range(0,82,12):
                        aa,bb=mo[t],mo[min(82,t+12)];v=y[aa:bb+1]
                        anni.append({**k,'anno':2020+t//12,'saldo':v[-1],'rendimento':100*(v[-1]/v[0]-1),'calo':100*(v/np.maximum.accumulate(v)-1).min()})
            sig=dec[dec.gruppo==g].sort_values('t').reset_index(drop=True).copy()
            u=np.minimum(mo+1,len(days)-1)
            for x in ['V','K','H','L']:
                zz=zb if x in ['V','K'] else zl
                val=zz[f'lungo_{g}_c1_{x}'][u]
                sig['log_'+x]=100*np.diff(np.log(val))
            sig['esito_F_H']=100*np.diff(np.log(zl[f'lungo_{g}_c1_F'][mo]/zl[f'lungo_{g}_c1_H'][mo]))
            if g=='FULL':save(sig,'interventi_'+m)
            for x in ['V','K']:
                rev=(sig['I_L']>sig['I_'+x])
                diff=sig['log_'+x]-sig.log_L
                guard.append(dict(area=m,gruppo=g,regola=x,interventi_L=(sig.I_L>0).sum(),evitati=rev.sum(),
                    maturi=(sig.n>=12).sum(),evitati_inizio=(rev&(sig.t<36)).sum(),evitati_dal2024=(rev&(sig.t>=48)).sum(),
                    allineati_H=(rev&(sig.log_H>sig.log_L)).sum(),rinunce=(rev&(sig.log_H<sig.log_L)).sum(),
                    meglio=(rev&(diff>1.e-8)).sum(),peggio=(rev&(diff< -1.e-8)).sum(),
                    log_durante=diff[rev].sum(),log_altri=diff[~rev].sum()))
            if g!='FULL':continue
            for i,j in pairs:
                y=mat[m,g,'c1',i];base=mat[m,g,'c1',j];a0=y-base
                years=(days[-1]-days[0])/np.timedelta64(1,'D')/365.2425
                def score(ix):return 100*(np.exp(y[ix].sum()/100/years)-np.exp(base[ix].sum()/100/years))
                ind=np.arange(82)
                delta.append(dict(area=m,prova=i,base=j,delta=score(ind),senza_migliore=score(ind!=a0.argmax()),senza_peggiore=score(ind!=a0.argmin()),
                    migliore=str(days[mo[a0.argmax()]])[:7],peggiore=str(days[mo[a0.argmin()]])[:7],senza_ultimo=score(ind<81),
                    senza_dicembre2023=score(ind!=47),positivi=(a0>1.e-8).sum(),negativi=(a0< -1.e-8).sum()))
        save(monthly,'saldi_'+m)
r=pd.DataFrame(ranks)
save(r.query("gruppo=='FULL'"),'ranking')
for (m,period,k),part in r[r.gruppo!='FULL'].groupby(['area','periodo','modello']):
    roc.append(dict(area=m,periodo=period,regola=k,vittorie_meta=(part.scarto>1.e-8).sum(),pari_meta=(abs(part.scarto)<=1.e-8).sum(),**part.select_dtypes(include='number').median().to_dict()))
save(roc,'ranking_meta');save(anni,'anni');save(pause,'pause');save(stat,'sostituzioni');save(guard,'rinunce');save(pd.concat(cut),'tagli');save(delta,'dipendenza')
def freq(n,b):
    rng=np.random.default_rng(29032026)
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
        for i,j in pairs:
            k=dict(area=m,scenario=sc,prova=i,base=j)
            d={};diff={}
            for v in ['CAGR','MaxDD','inizio','DD_inizio','nel2023','dal2024','fino2025','Calmar','costi','ordini']:
                u=np.array([X[m,g,sc,i][v]-X[m,g,sc,j][v] for g in G])
                d['delta_'+v]=u[0];d['med_'+v]=np.median(u[1:]);diff[v]=u
            c=diff['CAGR'][1:];dd=diff['MaxDD'][1:]
            d.update(vittorie=(c>1e-8).sum(),pari=(abs(c)<=1e-8).sum(),entrambi=((c>1e-8)&(dd>=-1e-8)).sum(),
                vittorie_inizio=(diff['inizio'][1:]>1e-8).sum(),vittorie_fino2025=(diff['fino2025'][1:]>1e-8).sum(),
                requisiti=(d['delta_inizio']>1e-8 and d['delta_CAGR']>=-1e-8 and d['delta_MaxDD']>=-1e-8 and d['med_CAGR']>1e-8))
            tables.append({**k,**d})
            vals=np.stack([mat[m,g,sc,i]-mat[m,g,sc,j] for g in G])
            for group,x in [('catalogo',vals[0]),('meta',vals[1:].mean(0))]:
                cols.append(x);keys.append(dict(**k,gruppo=group))
    save(tables,'confronti_'+sc)
    arr=np.stack(cols,axis=1)
    assert arr.shape==(82,108)
    for tipo in ['piano','completo']:
        ii=np.array([r['prova'] not in ['V','K'] or tipo=='completo' for r in keys])
        ix=np.flatnonzero(ii)
        assert len(ix)==dict(piano=84,completo=108)[tipo]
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
