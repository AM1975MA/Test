"""G8I. Partecipazione ipotetica e liquidabilità, senza cambiare i segnali."""
from orizzonti import *
from prezzi import rawbars,daymask
configure();e=area('TR');fac=factories();fast,py,_=cover(e,'FULL',fac);mo=e['mo']
a=load(R/'TR_FULL_eventi.npz');x=load(R/'TR_FULL_scenari.npz')
z=conditions(a,x)['RQ'];dt=e['days'][a['h']].astype('datetime64[D]');valid=~np.isin(dt,np.array(['2022-04-04','2022-07-04'],dtype='datetime64[D]'))
ref={**load(R/'TR_conto.npz'),**load(R/'TR_orizzonti.npz')}
rows=[];details=[];raw=rawbars(e);cat=e['meta']
for lag in [1,2]:
    for pct in [10.,3.,1.,.3,.1]:
        sc='test';S[sc]=(lag,pct/100,15,10)
        for tag,test in [('Z',z&False),('RQ',z),('senza_due',z&valid)]:
            plan=swapplan(a,test);y,o,c=fast(sc,plan)
            py(sc,plan,y,o)
            if pct in (10,1) and tag!='senza_due':
                k=('c' if pct==10 else 'v')+str(lag)+tag;verify(y,o,ref[k],ref[k+'o'])
            inv=inventory(e,y,o);d=exits(e,inv,sc)[0][1]
            k=o['day'].astype(int);j=o['id'].astype(int);qty=abs(o['qty']);eur=qty*o['price']
            u,ii=np.unique(k*len(cat)+j,return_inverse=True)
            t=u//len(cat);ids=u%len(cat);lots=np.bincount(ii,weights=qty)
            pv=lots/e['vol'][t,ids];pm=lots/e['med'][t,ids]
            assert max(pv.max(),pm.max())<=pct/100+1.e-9
            assert np.all(raw[2][t,ids]) and (cat['origine'].to_numpy()[ids]=='TR1846').all()
            assert (e['days'][t]>=pd.to_datetime(cat['listing']).to_numpy()[ids]).all()
            info=dict(ritardo=lag,limite_pct=pct,modello=tag);v=metric(y,mo)
            if tag=='Z':base=v
            rows.append(dict(**info,**v,rinvii=test.sum(),uscite_incomplete=d['bloccati'].sum(),residuo_massimo_pct=d['residuo_pct'].max(),
                  d22=v['ord22']-base['ord22'],d13=v['forti']-base['forti'],d_stallo=v['stallo']-base['stallo'],saldo_pct=100*(v['finale']/base['finale']-1)))
            if tag!='RQ' or pct!=10:continue
            for period in ['intero','ord22','forti','triennio']:
                sel=daymask(e,period)[t];tot=eur[sel[ii]].sum();crit=sel&((pv>.01)|(pm>.01))
                details.append(dict(**info,periodo=period,isin=len(np.unique(ids[sel])),eseguiti=sel[ii].sum(),etf_sedute=sel.sum(),
                    oltre_med=(sel&(pm>.01)).sum(),oltre_volume=(sel&(pv>.01)).sum(),oltre_unione=crit.sum(),eccedenze_pct=100*eur[crit[ii]].sum()/tot,
                    med_pct=100*eur[(sel&(pm>.01))[ii]].sum()/tot,solo_dopo_pct=100*eur[(crit&(pm<=.01))[ii]].sum()/tot,book_disponibile=0))
            rq=pd.DataFrame(dict(simulazione=tag,giorno=e['days'][k].astype('datetime64[D]'),isin=cat['isin'].to_numpy()[j],verso=np.where(o['qty']>0,'acquisto','vendita'),quantita_sim=qty,stop_sim=o['stop'],prezzo_sim=o['price'],pct_giorno=100*pv[ii],pct_mediana=100*pm[ii],ora_utc='',sede_mic='',bid='',quantita_bid='',ask='',quantita_ask='',profondita_per_taglio='',conferma_ora_utc='',conferma_quantita='',conferma_prezzo='',fonte=''))
            save(rq,'TR_RQ_requisiti_c'+str(lag),True)
save(rows,'capienza_rq');save(details,'liquidita_rq')
