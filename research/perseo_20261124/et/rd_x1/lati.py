from uscita import dati,P,Q
from criteri import S
from capienza import retro
from motore2 import prepara
import pandas as pd,numpy as np
assert __debug__
contr=[];log=[];pren=[];audit=[];racc=[]
for m in ['TR','USA','EU']:
    d=dati(m)
    with np.load(f'sim8/{m}_mercato.npz') as z:e=dict(z)
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:names=ar['names']
    ul=pd.read_csv('tmp8/data/W17/privato/universo.csv')
    ul=ul[ul.market==m].set_index('ticker').loc[names]
    with np.load(f'sim13r/{m}_piani.npz') as z:ids,w,q=tuple(z['FULL_Z_'+k] for k in ['ids','w','q'])
    with np.load(f'orig/run/{m}_piani.npz') as z:mode,br,cp,shock=tuple(z['FULL_'+k] for k in ['mode','br','cap','shock'])
    with np.load('orig/work/W31/privato/distanze/FULL_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
    sim=prepara(e,arrays,e['vol'])
    n,N=e['op'].shape
    ev=pd.read_csv(Q/f'eventi_{m}.csv')
    ev=ev[(ev.regola=='X')&(ev.replica>=0)&(ev.scenario.isin(S))].copy()
    ev['data']=e['days'][ev.k.to_numpy()]
    for nome in ('fonte','replica'):
        ii=ev[nome].to_numpy(int)
        ev[nome+'_id']=names[ii];ev[nome+'_descr']=ul.motivo.to_numpy()[ii]
    ev.to_csv(Q/f'proxy_{m}.csv',index=False)
    for sc,(lag,part,bp,slip) in S.items():
        ff={(b,s):d[f'{sc}_{b}_{s}'][-1] for b in (1,10) for s in (1,10)}
        start,fin=ff[10,10],ff[1,1]
        a=50*(np.log(ff[1,10]/start)+np.log(fin/ff[10,1]))
        b=50*(np.log(ff[10,1]/start)+np.log(fin/ff[1,10]))
        np.testing.assert_allclose(a+b,100*np.log(fin/start),atol=1.e-10)
        contr.append(dict(area=m,scenario=sc,ampio=start,solo_acquisti=ff[1,10],solo_vendite=ff[10,1],
            stretto=fin,acquisti_log=a,vendite_log=b,totale_log=a+b))
        for nome in ('Z','Y'):
            tag=nome+'_'+sc;ls=[]
            y,o,*_=sim(m,ids,w,mode,dist,cp,0,n-1,lag=lag,bp=bp,slip=slip,intere=1,volume=part,shock=shock,
              variante='E',vincolo='J',quote=q,bm=int(e['bm']),storico5=retro(e,part) if nome=='Y' else None,lista=ls)
            np.testing.assert_array_equal(y,d[tag]);np.testing.assert_array_equal(o,d[tag+'_o'])
            t=pd.DataFrame(ls,columns='k h j tipo desiderate inviate soglia'.split())
            mov=pd.DataFrame(o).rename(columns={'day':'k','id':'j'})
            mov['tipo']=np.select([mov.stop==1,mov.qty>0],['stop','acquisto'],'vendita')
            t=t.merge(mov,how='outer',on=['k','j','tipo'],validate='one_to_one')
            assert t.desiderate.notna().all()
            t['qty']=t.qty.fillna(0)
            assert (abs(t.qty)<=abs(t.inviate)).all()
            k=t.k.to_numpy(int);j=t.j.to_numpy(int)
            t['area']=m;t['scenario']=sc;t['regola']=nome;t['data']=e['days'][k];t['piano']=e['days'][t.h.to_numpy(int)]
            t['ticker']=names[j];t['symbol']=ul.symbol.to_numpy()[j];t['isin']=ul['isin'].to_numpy()[j]
            t['listing']=pd.to_datetime(ul.listing.to_numpy()[j],errors='coerce')
            t['prima_del_listing']=t.listing>t.data
            t['pc']=e['pc'][k,j];t['volume_precedente']=e['med'][k,j];t['volume_seduta']=e['vol'][k,j]
            t['euro_o_usd_da_verificare']=abs(t.inviate)*t.pc
            t['quote_non_eseguite']=abs(t.inviate-t.qty)
            t['prezzo_effettivo_documentato']=False
            pren.append(t)
            audit.append(dict(area=m,regola=nome,scenario=sc,righe=len(t),inviate=(t.inviate!=0).sum(),eseguite=len(o),
             parziali_o_ineseguite=(t.quote_non_eseguite>0).sum(),listing_assente=t.loc[t.qty!=0,'listing'].isna().sum(),
             precedenti_listing=t.loc[t.qty!=0,'prima_del_listing'].sum(),strumenti=t.loc[t.qty!=0,'ticker'].nunique()))
df=pd.concat(pren,ignore_index=True)
df.to_csv(Q/'richieste_sintetiche.csv',index=False)
sub=df[(df.area=='TR')&(df.regola=='Z')&(df.scenario=='c1')&(df.inviate!=0)]
sub=sub.sort_values('euro_o_usd_da_verificare',ascending=False).copy()
sub['quota_cumulata']=sub.euro_o_usd_da_verificare.cumsum()/sub.euro_o_usd_da_verificare.sum()
sub.to_csv(Q/'priorita_verifica_TR.csv',index=False)
pd.DataFrame(audit).to_csv(P/'copertura.csv',index=False)
pd.DataFrame(contr).to_csv(P/'lati.csv',index=False,float_format='%.11g')
l=pd.read_csv(P/'liquidazione.csv').query("area=='TR' and limite=='originale'")
a=pd.read_csv(P/'confronti.csv').query("area=='TR'")
for sc in S:
    j=l[l.scenario==sc].set_index('regola');t=a[a.scenario==sc].set_index('regola')
    num=t.loc['Y','finale']/t.loc['Z','finale'];rv=j.loc['Y','residuo_medio_pct']/j.loc['Z','residuo_medio_pct']
    dk=t.loc['Y','dd']-t.loc['Z','dd'];mx=j.loc['Y','residuo_massimo_pct']-j.loc['Z','residuo_massimo_pct']
    log.append(dict(scenario=sc,capitale_conservato=100*num,calo_residuo=100*(1-rv),delta_massimo_pp=mx,delta_dd_pp=dk,
        superato=(num>=.95 and rv<=2/3 and mx<=0 and dk>=-2)))
pd.DataFrame(log).to_csv(P/'soglie_liquidita.csv',index=False,float_format='%.11g')
print(pd.DataFrame(contr).round(2).to_string(index=False))
print(pd.DataFrame(log).round(2).to_string(index=False))
