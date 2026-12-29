"""F05. Riscontri delle traiettorie e bande appaiate per famiglie prestabilite."""
import numpy as np,pandas as pd,sys
from pathlib import Path
assert __debug__
P=Path(__file__).resolve().parent
r,u=map(Path,sys.argv[1:3])
u.mkdir(exist_ok=True,parents=True)
areas=sys.argv[3:] or ['TR','USA','EU']
def read(tag):return pd.concat([pd.read_csv(r/f'{m}_{tag}.csv') for m in areas],ignore_index=True)
def write(tab,name):
    if not isinstance(tab,pd.DataFrame):tab=pd.DataFrame(tab)
    tab.to_csv(u/(name+'.csv'),index=False,float_format='%.10g')
a=read('esiti')
assert len(a)==2545*len(areas) and not a.duplicated(['area','chiave']).any()
allx=a[a.gruppo=='FULL']
write(allx,'cataloghi')
ss=read('stress')
assert len(ss)==116*len(areas)
write(ss,'sensibilita')
stats=read('scelte')
assert len(stats)==34*31*2*2*len(areas)
stats['universo']=np.where(stats.gruppo=='FULL','intero','meta')
write(stats.groupby(['area','universo','ramo','metodo','scelta']).size().reset_index(name='numero'),'selettore')
write(read('tagli'),'tagli')
orig=pd.read_csv(P/'storico/riferimenti.csv')
bridges=[]
for m in areas:
    for short,long in [('LIB','Esteso_libero'),('GRA','Esteso_graduale')]:
        for sc,name in [('c1','ritardo1'),('c2','ritardo2'),('c0','base')]:
            old=orig[(orig.prova=='W11')&(orig.area==m)&(orig.modello==long)]
            base=old[old.scenario=='base'].iloc[0]
            lag=old[old.scenario==name].iloc[0]
            f=allx[(allx.area==m)&(allx.scenario==sc)&(allx.ramo==short)].set_index('metodo')
            for k,rec in [('origine',base),('ritardo',lag),('vigilia',f.loc['V']),('prenotata',f.loc['B']),('combinata',f.loc['C'])]:
                if k=='origine':prev=rec.CAGR
                bridges.append(dict(area=m,ramo=short,scenario=sc,stadio=k,CAGR=rec.CAGR,MaxDD=rec.MaxDD,finale=rec.finale,delta=rec.CAGR-prev,ordini=rec.movimenti if 'movimenti' in rec else rec.ordini,costi=rec.costi))
                prev=rec.CAGR
write(bridges,'raccordo')
# Percorso corrispondente e portafogli interni storici
long=[(x+'_'+met,x+'_B') for x in ['H','BP'] for met in ['C','P','R','M']]+[('H_C','BP_C'),('H_B','BP_B')]
short=[(x+'_'+met,'H_'+met) for x in ['L','A','E','BP'] for met in ['B','C']]+[(x+'_C',x+'_B') for x in ['H','BP','L','A','E']]
am=[];yr=[];nc=[];wide={}
for m in areas:
    with np.load(r/f'{m}_nav.npz') as Z,np.load(r/f'{m}_sensnav.npz') as S,np.load(r/f'{m}_sensordini.npz') as F,np.load(r/f'{m}_ordini.npz') as O:
        days=Z['days'];mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        assert len(mo)==83
        for line in a[a.area==m].itertuples():
            key=line.chiave;x=Z[key];begin=0 if line.periodo=='lungo' else 48
            positions=mo[begin:]-mo[begin]
            mret=np.diff(np.log(x[positions]))*100
            assert np.isclose(100*np.log(line.finale/10000),mret.sum())
            wide[m,line.periodo,line.gruppo,line.scenario,line.ramo+'_'+line.metodo]=mret
            if line.gruppo!='FULL':continue
            sig='_'.join([line.periodo,line.ramo,'standard',line.metodo])
            if line.scenario=='c1' and sig in S.files:
                np.testing.assert_array_equal(x,S[sig])
                np.testing.assert_array_equal(F[sig],O[key])
            ym=days[mo[begin:-1]].astype('datetime64[M]').astype(str)
            if line.scenario=='c1':
                for i,t in enumerate(ym):am.append(dict(area=m,chiave=key,mese=t,log_pct=mret[i],saldo=x[positions[i+1]]))
            k=dict(area=m,periodo=line.periodo,scenario=line.scenario,ramo=line.ramo,metodo=line.metodo)
            for y in range(int(ym[0][:4]),2027):
                ids=np.flatnonzero(np.char.startswith(ym,str(y)))
                z=x[positions[ids[0]]:positions[ids[-1]+1]+1]
                yr.append(dict(**k,anno=y,mesi=len(ids),rendimento=100*(z[-1]/z[0]-1),calo=100*(z/np.maximum.accumulate(z)-1).min()))
            i=np.argsort(mret)[-3:][::-1]
            nc.append(dict(**k,mesi=len(mret),positivi=(mret>1e-10).sum(),migliore=ym[i[0]],secondo=ym[i[1]],terzo=ym[i[2]],anno2026_log=mret[-10:].sum(),totale_log=mret.sum(),primi3_log=mret[i].sum(),annuo_log_senza3=12*np.delete(mret,i).mean()))
write(am,'mesi');write(yr,'anni');write(nc,'concentrazione')
meta=[];tails=[];bande=[]
for periodo,contr in [('lungo',long),('breve',short)]:
    for sc in ['c1','c2','s1','s2']:
        cols=[];keys=[]
        for m in areas:
            sub=a[(a.area==m)&(a.scenario==sc)&(a.periodo==periodo)].copy()
            sub['tag']=sub.ramo+'_'+sub.metodo
            gs=sorted(set(sub.gruppo)-{'FULL'})
            assert len(gs)==30
            db=sub.set_index(['tag','gruppo'])
            for first,bench in contr:
                k=dict(area=m,periodo=periodo,scenario=sc,prova=first,contro=bench)
                i=db.loc[first].loc[gs];j=db.loc[bench].loc[gs]
                out={}
                for v in ['CAGR','MaxDD','fino2025','nel2026','costi','ordini','Calmar','Sortino']:
                    d=i[v]-j[v]
                    out['delta_'+v]=d.median()
                    out['positivi_'+v]=(d>1e-8).sum()
                    out['mediana_'+v]=i[v].median()
                    out['riferimento_'+v]=j[v].median()
                out['entrambi']=((i.CAGR>j.CAGR)&(i.MaxDD>=j.MaxDD)).sum()
                out['p10'],out['p90']=(i.CAGR-j.CAGR).quantile([.1,.9])
                meta.append({**k,**out})
                for typ,gr in [('intero',['FULL']),('meta',gs)]:
                    avg=lambda tag:np.mean([wide[m,periodo,g,sc,tag] for g in gr],axis=0)
                    x=avg(first)-avg(bench)
                    cols.append(x);keys.append({**k,'universo':typ})
                    top=x.argsort()[-3:];t=datetime0='2020-01' if periodo=='lungo' else '2024-01'
                    tails.append(dict(**keys[-1],totale_log=x.sum(),fino2025_log=x[:-10].sum(),nel2026_log=x[-10:].sum(),massimo_mese=str(np.datetime64(t,'M')+int(top[-1])),massimo=x.max(),positivo=(x>1e-10).sum(),negativo=(x< -1e-10).sum(),log_senza1=x.sum()-x.max(),log_senza3=x.sum()-x[top].sum()))
        x=np.stack(cols,axis=1)
        for label,xx in [('intero',x),('fino2025',x[:-10])]:
            n=len(xx);est=xx.mean(0)*12
            for length in (3,6,12):
                rng=np.random.default_rng(29032026)
                idx=rng.integers(n,size=(10000,(n+length-1)//length))
                ii=((idx[:,:,None]+np.arange(length))%n).reshape(len(idx),-1)[:,:n]
                freq=np.zeros((10000,n),np.float64)
                np.add.at(freq,(np.arange(10000)[:,None],ii),1)
                assert np.all(freq.sum(1)==n)
                draws=(freq@xx)*(12/n)
                sd=draws.std(0,ddof=1)
                ok=sd>1.e-10
                mx=np.max(abs((draws[:,ok]-est[ok])/sd[ok]),axis=1)
                q=np.quantile(mx,.95,method='higher')
                for i,key in enumerate(keys):
                    z=q*sd[i] if ok[i] else np.nan
                    bande.append(dict(**key,finestra=label,mesi=n,blocco=length,contrasti=len(keys),attivi=int(ok.sum()),log_annuo=est[i],se=sd[i],critico=q,basso=est[i]-z,alto=est[i]+z,p_maxT=(1+(mx>=abs(est[i]/sd[i])).sum())/10001 if ok[i] else np.nan))
write(meta,'meta');write(tails,'differenze');write(bande,'bande')
print(len(a),'percorsi',len(stats),'scelte',len(meta),'confronti',len(bande),'bande')
