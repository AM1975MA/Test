"""Statistiche appaiate. Tutti i panieri condividono gli stessi mesi."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from itertools import product
B=Path('W17');P=B/'privato'
keys=[f'{i:02d}{s}' for i,s in product(range(1,16),'AB')]
df=pd.read_csv(P/'universo.csv',keep_default_na=False)
def save(name,ls,cols):
 t=pd.DataFrame(ls,columns=cols.split());t.to_csv(B/(name+'.csv'),index=False,float_format='%.10g');return t
def load(name):
 return pd.concat([pd.read_csv(P/u/(name+'.csv'),float_precision='round_trip') for u in keys],ignore_index=True)
audit=load('audit');assert len(audit)==270 and audit.erroreNAV.max()<1e-6 and audit.cassaMin.min()>=-1.e-6
audit.to_csv(B/'audit.csv',index=False)
monthly=load('mesi');assert len(monthly)==9180
monthly['rendimento_pct']=100*np.expm1(monthly.logret);monthly.drop(columns='logret').to_csv(B/'mesi.csv',index=False,float_format='%.10g')
sc=load('scelte');assert len(sc)==6120 and (sc.fino<sc.mese).all()
sc.groupby(['area','selettore','strategia']).size().rename('scelte').reset_index().to_csv(B/'frequenze.csv',index=False)
# Diagnostica temporale supplementare. Un'unica sequenza di indici per tutte le metà e tutti i modelli.
rng=np.random.default_rng(17027)
ix=((rng.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
mult=np.array([np.bincount(a,minlength=34) for a in ix])
models=[];pair=[];summary=[];new=[];points=[];risk=[];freq=[];det=[]
periods=[('tot',0,34),('2024',0,12),('2025',12,24),('2026',24,34)]
for m in ['TR','USA','EU']:
 t=df[df.market==m].reset_index(drop=True)
 ref=np.load('W16/'+m+'_ris.npz')
 d=pd.DatetimeIndex(ref['dates']);mo=ref['mo'][48:]
 years=(d[mo[-1]]-d[mo[0]]).days/365.2425
 r={};store={};new_tr=t.listing.ge('2024-01-01').to_numpy()
 recent=t.coorte.str.startswith('indice_').to_numpy()
 A=audit[audit.area==m]
 for tag in ['G','L','M']:
    x=monthly.query('area==@m and modello==@tag').pivot(index='gruppo',columns='mese',values='logret')
    assert list(x.columns)==list(d[mo[:-1]].to_period('M').astype(str)) and list(x.index)==keys
    r[tag]=x.to_numpy();store[tag]=[]
    newids=set();hit=0;ordn=0;npan=0;seen=set()
    for k,key in enumerate(keys):
        with np.load(P/key/f'{m}_conti.npz') as z:
            v=z[tag];orders=z[tag+'_ord']
            np.testing.assert_allclose(np.diff(np.log(v[mo-mo[0]])),r[tag][k],atol=1.e-12)
            bought=orders[orders['qty']>0]
            assert t[key].values[bought['id']].all()
            ids=set(bought['id']);seen.update(ids)
            recent_ids=ids&set(np.flatnonzero(recent))
            listings=ids&set(np.flatnonzero(new_tr))
            npan+=int(bool(recent_ids))
            det.append([key,m,tag,len(ids),len(recent_ids),len(listings) if m=='TR' else None])
            add=recent_ids if m!='TR' else listings
            hit+=int(bool(add));newids.update(add);ordn+=sum(x in add for x in bought['id'])
            g=100*np.expm1(r[tag][k].sum()/years)
            dd=100*np.min(v/np.maximum.accumulate(v)-1)
            dr=v[1:]/v[:-1]-1
            store[tag].append([g,dd,v[-1],np.sqrt(252)*dr.mean()/dr.std(ddof=1),len(orders),sum(orders['stop'].astype(int)),orders['fee'].sum()])
            models.append([key,m,tag,*store[tag][-1],*[100*np.expm1(r[tag][k,i:j].sum()) for _,i,j in periods[1:]]])
    store[tag]=np.array(store[tag]);s=store[tag]
    h=A[A.modello==tag].mesi_H
    freq.append([m,tag,h.sum(),34*len(h),h.median(),sum(h==0),sum(h==34)])
    risk.append([m,tag,*np.percentile(s[:,0],[10,50,90]),s[:,0].min(),s[:,0].max(),sum(s[:,0]>0),*np.median(s[:,1:],axis=0),min(s[:,1])])
    new.append([m,tag,'quotati_Xetra_dal_2024' if m=='TR' else 'prima_chiusura_dal_2024',len(seen),len(newids),ordn,hit,npan])
 for a,b in [('G','M'),('L','M'),('G','L')]:
    lab=a+'-'+b
    u,v=r[a],r[b]
    boots=np.median(100*(np.exp(u@mult.T/years)-np.exp(v@mult.T/years)),axis=0)
    for per,i,j in periods:
        duration=years if per=='tot' else 1.
        delta=100*(np.exp(u[:,i:j].sum(1)/duration)-np.exp(v[:,i:j].sum(1)/duration))
        win=delta>1e-8;tie=abs(delta)<=1e-8
        both=win.reshape(-1,2).sum(1)
        if per=='tot':
            np.testing.assert_allclose(delta,store[a][:,0]-store[b][:,0],atol=1e-10)
            for k,key in enumerate(keys):
                pair.append([m,key,lab,delta[k],sum(u[k]>v[k]+1.e-12),np.median(100*(np.exp(u[k])-np.exp(v[k]))),store[a][k,1]-store[b][k,1]])
        summary.append([m,lab,per,*np.percentile(delta,[10,50,90]),delta.min(),delta.max(),sum(win),sum(tie),sum(both==2),sum(both==1),sum(both==0),np.median((u[:,i:j]>v[:,i:j]+1.e-12).sum(1)),*(np.percentile(boots,[2.5,97.5]) if per=='tot' else [None,None])])
    for omit,i,j in periods[1:]:
        mask=np.ones(34,bool);mask[i:j]=False
        # Sensibilità descrittiva sulle osservazioni residue, annualizzazione in mesi.
        delta=100*(np.exp(u[:,mask].mean(1)*12)-np.exp(v[:,mask].mean(1)*12))
        points.append([m,lab,omit,mask.sum(),np.median(delta),sum(delta>1e-8)])
save('conti',models,'gruppo area modello CAGR calo saldo Sharpe ordini stop commissioni_15pb r2024 r2025 r2026')
save('coppie',pair,'area gruppo confronto delta_CAGR mesi_vinti mediana_mensile_pp miglioramento_calo_pp')
s=save('confronti',summary,'area confronto periodo p10 mediana p90 min max positivi pari entrambe una nessuna mediana_mesi_vinti boot025 boot975')
save('senza_anno',points,'area confronto anno_omesso mesi_residui delta_annuo_mediano positivi')
save('rami',freq,'area modello mesi_storico mesi_totali mediana_mesi_storico solo_ridge solo_storico')
save('ingressi',new,'area modello criterio distinti distinti_recenti acquisti_recenti panieri_con_recenti panieri_con_prima_chiusura_dal_2024')
save('presenze',det,'gruppo area modello distinti prima_chiusura_dal_2024 quotazione_TR_dal_2024')
f=save('rischio',risk,'area modello p10_CAGR mediana_CAGR p90_CAGR minimo_CAGR massimo_CAGR CAGR_positivi mediana_calo mediana_saldo mediana_Sharpe mediana_ordini mediana_stop mediana_costi_15pb peggior_calo')
print(f.round(2).to_string(index=False))
print(s[s.periodo=='tot'].round(2).to_string(index=False))
