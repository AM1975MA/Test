"""Sintesi e diagnostica descrittiva successiva. Non cambia la regola del piano."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,'f23')
from criteri import eta,S
from collettivo import etichette
Q=Path('f23tr/risultati');V=Path('simtr')
def save(rows,name):pd.DataFrame(rows).to_csv(Q/(name+'.csv'),index=False,float_format='%.12g')
def pct(logret):return 100*np.expm1(logret.sum())
with np.load('sim8/TR_mercato.npz') as e:
    ok=e['ok'];op=e['op'];div=e['div'];mo=e['mo'];days=e['days'];bm=int(e['bm']);med=e['med'];pc=e['pc']
with np.load('sim3/TR_nav.npz') as e:hv=e['lungo_FULL_c1_H'][mo]
strong=hv[1:]/hv[:-1]>=1.1
t=np.arange(82);normal=(t>=24)&(t<47)&~strong;period=(t>=24)&(t<60)
assert strong.sum()==13 and normal.sum()==22
a,b=mo[24],mo[60];d36=slice(a+1,b+1)
labels=np.array([str(days[u])[:7] for u in mo[:-1]])
tab=etichette('TR')[1].reset_index();nc=len(tab)
summary=[];annual=[];months=[];cover=[];omissions=[];criteria=[];pairs=[];pieces=[]
for sc in S:
    s=pd.read_csv(V/(sc+'_scelte.csv'));z=np.load(V/(sc+'.npz'))
    ch=s[s.scelto!=s.proposto];rnk=s[s.motivo=='graduatoria']
    orig=np.unique(z['base'][z['w']>0]);new=np.unique(z['ids'][z['w']>0])
    cols=tab[['ticker','symbol','isin','macro','esposizione','gruppo17']].copy()
    cols.insert(0,'id',np.arange(nc));cols['sedute_valide']=ok.sum(0)
    cols['ammesso']=z['ammessi'];cols['in_graduatoria']=z['classificati']
    cols['scelto_al_posto_di_altro']=np.bincount(ch.scelto,minlength=nc)
    for k in ['uscita','proposto','scelto']:s['ticker_'+k]=s[k].map(tab.ticker)
    s.to_csv(V/(sc+'_nomi.csv'),index=False)
    m1=dict(scenario=sc,linee=nc,con_dati=ok.any(0).sum(),proposte=len(s),
            ammissibili=(z['ammessi']>0).sum(),valutati=(z['classificati']>0).sum(),
            avvio=(s.motivo=='avvio_modello').sum(),uniformi=(s.motivo=='stima_uniforme').sum(),
            graduatorie=len(rnk),cambi=len(ch),date_cambio=ch.k.nunique(),cambi36=ch.k.between(a,b-1).sum(),
            min_gruppo=rnk.idonei.min(),mediana_gruppo=rnk.idonei.median(),max_gruppo=rnk.idonei.max(),
            piani_orig=len(orig),piani_liberi=len(new),nuovi_nomi=len(set(new)-set(orig)),riscontri=int(z['controlli_stime']))
    cover.append(m1)
    # Diagnostica lorda a parità di date, senza stop o costi. Solo coppie con entrambe le aperture.
    for horizon in [5,21,63]:
        for label,subset in [('intero',ch),('2022-24',ch[ch.k.between(a,b-1)])]:
            diffs=[];rel=[]
            for row in subset.itertuples():
                k=row.k;end=k+horizon;ids=[row.proposto,row.scelto]
                if end>=len(days) or not ok[[k,end]][:,ids].all():continue
                ret=(op[end,ids]+div[k+1:end+1,ids].sum(0))/op[k,ids]-1
                diffs.append(100*(ret[1]-ret[0]))
                c=pc[k,ids]*med[k,ids];rel.append(c[1]/c[0])
            dv=np.array(diffs)
            pairs.append(dict(scenario=sc,periodo=label,sedute=horizon,cambi=len(subset),osservabili=len(dv),
                migliori=(dv>0).sum(),media_pp=dv.mean(),mediana_pp=np.median(dv),liquidita_relativa_mediana=np.median(rel)))
    R={};stats={}
    for name in ['Z','g','gL','E','EL','X','XL']:
        v=z[name];o=z['ordini_'+name];et=eta(v);dd=100*(v/np.maximum.accumulate(v)-1)
        r=R[name]=np.diff(np.log(v[mo]));j=o['id'].astype(int);k=o['day'].astype(int)
        buy=o['qty']>0;cols['acquisti_'+name]=np.bincount(j[buy],minlength=nc)
        pos=np.zeros(ok.shape,dtype=np.int32);np.add.at(pos,(k+1,j),o['qty'].astype(int));pos=pos.cumsum(0,dtype=np.int32)
        assert pos.min()>=0
        stale=((pos>0)&~ok)
        cr=100*o['fee']/v[mo[np.searchsorted(mo,k,side='right')-1]]
        row=stats[name]=dict(scenario=sc,conto=name,finale=v[-1],totale=pct(r),
            CAGR=100*((v[-1]/v[0])**(365.2425/((days[-1]-days[0])/np.timedelta64(1,'D')))-1),
            MaxDD=dd.min(),stallo82=(et>=63).sum(),attesa_max=et.max(),
            r36=pct(r[period]),stallo36=(et[d36]>=63).sum(),DD36=dd[d36].min(),
            ord22=pct(r[normal]),biennio=pct(r[24:48]),prima2024=pct(r[:48]),dal2024=pct(r[48:]),
            forti=pct(r[strong]),numero=(r[strong]>=np.log(1.1)-1.e-12).sum(),altri69=pct(r[~strong]),
            ordini=len(o),spese=o['fee'].sum(),spese_norm=cr.sum(),stop=o['stop'].sum(),
            distinti=len(set(j[buy])),nuovi_acquistati=len(set(j[buy])-set(orig)-{bm}),
            giorni_prezzo_assente=stale.any(1).sum(),assenti_fine=stale[-1].sum())
        summary.append(row)
        for i in t:
            sl=slice(mo[i]+1,mo[i+1]+1);sel=(k>=mo[i])&(k<mo[i+1])
            months.append(dict(scenario=sc,conto=name,mese=labels[i],forte=int(strong[i]),ordinario22=int(normal[i]),rendimento=100*np.expm1(r[i]),
                finale=v[mo[i+1]],stallo=(et[sl]>=63).sum(),ordini=sel.sum(),costi=o['fee'][sel].sum()))
        for i in range(0,82,12):
            end=min(i+12,82);sel=(k>=mo[i])&(k<mo[end]);sl=slice(mo[i]+1,mo[end]+1)
            annual.append(dict(scenario=sc,conto=name,anno=2020+i//12,mesi=end-i,rendimento=pct(r[i:end]),finale=v[mo[end]],
               stallo=(et[sl]>=63).sum(),costi=o['fee'][sel].sum(),ordini=sel.sum()))
        if name.endswith('L'):
            ref=stats[name[0]];tol=1.e-8
            tests={key:int(direction*(row[key]-ref[key])>=thr-tol) for key,direction,thr in [
                  ('stallo36',-1,21),('ord22',1,2),('DD36',1,0),('r36',1,0),('forti',1,0),('numero',1,0),
                  ('stallo82',-1,0),('MaxDD',1,0),('CAGR',1,0)]}
            criteria.append(dict(scenario=sc,conto=name,base=name[0],superati=sum(tests.values()),**tests))
            dif=r-R[name[0]]
            for seg,mask in [('82',t>=0),('36',period),('ord22',normal),('forti',strong)]:
                ix=np.flatnonzero(mask);ix=ix[np.argsort(-dif[ix],kind='stable')]
                omissions.append(dict(scenario=sc,conto=name,periodo=seg,delta_pp=pct(r[ix])-pct(R[name[0]][ix]),
                    tolti=' '.join(labels[ix[:3]]),senza3_pp=pct(r[ix[3:]])-pct(R[name[0]][ix[3:]])))
            for i in t:
                pieces.append(dict(scenario=sc,conto=name,mese=labels[i],delta_log=100*dif[i],
                    delta_pp=100*(np.exp(r[i])-np.exp(R[name[0]][i])),forte=int(strong[i]),ordinario22=int(normal[i])))
    cols.to_csv(V/(sc+'_copertura_ETF.csv'),index=False)
    z.close()
for rows,file in [(summary,'risultati'),(annual,'annuali'),(months,'mensili'),(cover,'copertura'),(criteria,'criteri'),
                  (pairs,'coppie'),(pieces,'differenze'),(omissions,'omissioni')]:save(rows,file)
print(pd.DataFrame(summary).round(2).to_string(index=False))
print(pd.DataFrame(cover).to_string(index=False))
