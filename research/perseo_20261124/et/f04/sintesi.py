"""F04. Aggregati di sintesi. La famiglia dei confronti è distinta per calendario e ritardo."""
import sys,pandas as pd,numpy as np
from pathlib import Path
src,dst=map(Path,sys.argv[1:3])
def read(f):return pd.read_csv(f)
def save(x,f):x.to_csv(dst/f,index=False,float_format='%.11g')
rows=[];flow=[];imp=[]
for t,label in zip([1,2],['base','conti']):
    for cal,name in [('archiviato',label),('esteso','rev'+str(t))]:
        E=src/name/'esiti'
        def get(f):return read(E/(f+'.csv'))
        def filtered(f):
            v=get(f)
            return v[(v.cassa=='prenotata')&(v.periodo=='intero')]
        b=filtered('bande').query("contro=='BP' and blocco==6")
        h=filtered('meta').query("contro=='BP'")
        c=filtered('cataloghi')
        for (m,s),v in c.groupby(['area','scenario']):
            tab=v.set_index('ramo')
            assert len(tab)==6
            q=h[(h.area==m)&(h.scenario==s)].iloc[0]
            r=b[(b.area==m)&(b.scenario==s)].iloc[0]
            row=dict(calendario=cal,sedute=t,area=m,scenario=s)
            for x in ['H','BP','ETF','R','M126','H_modoBP']:
                for k in ['CAGR','MaxDD','finale','Calmar','Sortino','ordini','costi']:
                    row[x+'_'+k]=tab.loc[x,k]
            rows.append(dict(**row,delta=tab.loc['H','CAGR']-tab.loc['BP','CAGR'],vantaggio_mediano=q.mediana_CAGR,vittorie=q.vince_CAGR,log_annuo=r.log_annuo,basso=r.basso,alto=r.alto))
        data=pd.concat([read(E/(m+'_percorsi.csv')) for m in ['TR','USA','EU']]).query("periodo=='intero'")
        assert len(data)==1872 and data.scarto_nav.max()<1e-6
        if cal=='archiviato':ref=data
        else:
            keys=['gruppo','area','scenario','cassa','ramo']
            comb=data.merge(ref,on=keys,validate='one_to_one',suffixes=['','_prima'])
            comb['scarto']=comb.CAGR-comb.CAGR_prima
            comb['variazione']=abs(comb.scarto)>1e-8
            comb['sedute']=t
            imp.append(comb.groupby(['sedute','area','scenario','cassa','ramo']).agg(percorsi=('ramo','size'),diversi=('variazione','sum'),min_CAGR_pp=('scarto','min'),max_CAGR_pp=('scarto','max')).reset_index())
        z=src/'vcal' if cal=='esteso' else dst/'revisione'
        x=pd.concat([read(z/f'conti_{t}_{m}.csv') for m in ['TR','USA','EU']])
        assert x.ordini.sum()==data.ordini.sum() and x.errore_NAV.max()<1.e-6
        assert x.query("cassa=='prenotata'").oltre_cap.sum()==0 and x.residuo_minimo.min()>=-1.e-6
        x['calendario']=cal
        flow.append(x)
u=pd.DataFrame(rows)
assert len(u)==24 and ((u.basso<0)&(u.alto>0)).all()
save(u,'sintesi.csv');save(pd.concat(imp),'impatto.csv')
f=pd.concat(flow);save(f,'controlli.csv')
print(f[['percorsi','sedute','ordini','richieste']].sum(),f.errore_NAV.max())
print(u[(u.calendario=='esteso')][['sedute','area','scenario','H_CAGR','BP_CAGR','delta','vantaggio_mediano','vittorie','basso','alto']].round(3).to_string(index=False))
