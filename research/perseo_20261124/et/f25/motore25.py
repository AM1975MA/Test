"""F25. Stato completo di F23. Derivato da W10, W28 e simulatore F04. Le scelte di invio usano solo la vigilia."""
import numpy as np
from math import floor
FILL=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])
def prepara(market,arrays,vol):
    def simula(m,ids,w,mode,dist,cap,start,end,lag=0,bp=15,slip=0,intere=0,volume=0,shock=True,nominale=None,metodo="C",passivo=False,registro=None,variante="C",eventi=None,blocca_prezzo=False,vincolo='',singolo=None,prudente=True,escludi=(),fisso=1,dopo=False,quote=None,bm=None,flags=None,calc=None,fit=None,month=None,raccolta=None,diario=None,decidi=None,stati=None,ripresa=None,attese=None,selettore=None,fotografie=None):
        """Output NAV locale, movimenti con giorno assoluto, numero di richieste d'acquisto ridotte per volume."""
        if nominale is None: nominale=(m=='TR' and bool(intere))
        assert metodo=="C" and variante in ("C","G","E","D","ED","V","Q")
        post=variante!="C"
        ingresso=variante in ("E","ED")
        differito=dopo or variante in ("D","ED")
        misure=dict(anticipati=0,prima_bloccata=0,scadenze=0,confermati=0,nuovi=0,nuovi_stop=0,nuovi_gap=0,extra_due=0,attivi_max=0,senza_pc=0,no_riesame=0,uscite_coda=0)
        assert vincolo in ('','J','K','X')
        watch={};cost={};impediti=set()
        misure.update(avvisi=0,rinvii=0,titoli_rinviati=0,attese_dati=0)
        q=market
        p=metodo in ("C","P")
        r=metodo in ("C","R")
        minimo=metodo in ("M","C")
        memo=set()
        obslog=[0]*8
        drift=0.
        assert metodo in ("B","C","P","R","M","V","S","G")
        op,lo,pc,obs,conf,med,div=arrays
        n,N=q['O'].shape
        assert 0<=start<end<n and 0<=lag and volume>=0
        assert ids.shape==w.shape==(n,2) and len(mode)==n
        shock=np.broadcast_to(shock,(n,))
        cap=np.broadcast_to(cap,(n,))
        if quote is not None:
            assert quote.shape==(n,2) and (quote>=0).all() and (quote.sum(1)<=1.).all()
            assert 0<=bm<N-2
        misure.update(incroci=0,giorni_indice=0,proposte=0,ammissibili=0,rinviate=0,dimezzate=0,protette=0,fasce=0,accorpate=0)
        cash=10000.
        limite_cambio=-1
        pending={};urgent=set();partial=miss=delay=0;worst=0;queue=0
        actual=vol
        pos={}; gates={}; records=[]
        cd=0; last={}; last_f=-1.; last_cash=0.
        acc=0.; blocked=0; force=False; rate=bp/10000.; eps=1.e-12
        nav=np.empty(end-start+1)
        # Un ramo controfattuale riparte un istante prima dell'asta, prima dello stacco.
        scade=-1;impronta=None;lock=False; limiti={};origine=-1
        if ripresa is not None:
            cash,acc,cd,last_f,last_cash,force,scade,impronta,lock,origine,vincoli,*obj=ripresa
            limiti=vincoli.copy()
            pos,gates,cost,watch,pending,urgent,memo,last=[v.copy() for v in obj]
        for k in range(start,end+1):
            salva=fotografie is not None and k in fotografie
            if stati is not None or salva:
                prima=(cash,acc,cd,last_f,last_cash,force,scade,impronta,lock,origine,limiti.copy())+tuple(v.copy() for v in (pos,gates,cost,watch,pending,urgent,memo,last))
                if salva:fotografie[k]=prima
            h=k-lag
            if div is not None:
                acc+=sum(num*div[k,j] for j,num in pos.items())
            val=cash+sum(num*op[k,j] for j,num in pos.items())
            nav[k-start]=val+acc
            assert val>0
            if k==end or (ripresa is None and h<start):continue
            if selettore is not None: ids[h]=selettore(h,k,pos,cash,cost,gates,urgent)
            tar={}
            for i in (0,1):
                j=int(ids[h,i]); x=w[h,i]
                assert 0<=j<N and 0<=x<=1+eps
                if j<N-2 and x>0:tar[j]=tar.get(j,0.)+x
            plan_cash=max(0.,1.-sum(tar.values()))
            assert sum(tar.values())<=1+1e-10
            systemic=False
            if shock[h] and h>0:
                ud=q['ud1'][h-1];un=q['uneg'][h-1]
                if ud>=.70 or un>=.75:
                    pg=sum(x*q['gap'][h-1,j] for j,x in tar.items())
                    systemic=(pg<=-.032 and ud>=.70) or (pg<=-.044 and un>=.75)
            rule=q['cooldown_rule'][h]
            if rule==1 and cd and not systemic and q['recovery'][h]:cd=0
            f=1.
            if systemic:f=.25;cd=3
            elif cd:f=(4-cd)*.25 if rule==2 else .25;cd-=1
            f=min(f,cap[h])
            excluded=False
            riesame=list(tar)
            # Riesaminare il blocco anche al passaggio da componente attiva a passiva.
            if quote is not None and quote[h,1]>0 and bm in gates and bm not in tar:
                riesame.append(bm)
            for j in riesame:
                if j not in gates:continue
                first,deadline,level,alarm=gates[j]
                # conf[u] è la conferma sulla chiusura u+2. Lo sblocco a tempo resta separato.
                expire=k>=deadline
                a0=max(first,lag+3)
                after=max(a0,alarm+lag+2)
                orig=(not expire and any(conf[t-3-lag,j]>=level for t in range(a0,k+1)))
                mature=orig and (a0==after or any(conf[t-3-lag,j]>=level for t in range(after,k+1)))
                if j not in urgent and orig and not mature and post:misure["prima_bloccata"]+=1
                if j not in urgent and (expire or (mature if post else orig)):
                    if expire:misure["scadenze"]+=1
                    elif not mature:misure["anticipati"]+=1
                    else:misure["confermati"]+=1
                    if eventi is not None:eventi.append((k,j,"scadenza" if expire else "conferma" if mature else "prematura",alarm,level,0.))
                    del gates[j]
                elif j in tar:
                    excluded=True
                    del tar[j]
            if excluded:
                mass=sum(tar.values())+plan_cash
                if mass>0:
                    tar={j:x/mass for j,x in tar.items()}
                    plan_cash/=mass
                f*=mass
            libero=(not urgent and not excluded and f>=1.-eps and not systemic and not pending)
            # La quota di mercato si somma dopo la difesa sulla parte attiva.
            protetto=None
            if quote is not None:
                wh,wi=quote[h]
                if wh<1. or wi>0:
                    tar={j:x*wh*f for j,x in tar.items() if x*wh*f>0}
                    if wi>0:
                        if bm in tar:misure['incroci']+=1
                        elif bm not in gates and bm not in urgent:protetto=bm
                        if bm not in gates and bm not in urgent:
                            tar[bm]=tar.get(bm,0.)+wi
                            misure['giorni_indice']+=1
                    f=1.
                    assert sum(tar.values())<=1+1e-10
                    plan_cash=max(0.,1.-sum(tar.values()))
            if decidi is not None:
                firma=(f,tuple(sorted(tar.items())))
                if firma!=impronta:lock=False;scade=-1
                if not libero:scade=-1
                impronta=firma
            reb=(passivo and not records) or force or abs(f-last_f)>eps or abs(plan_cash-last_cash)>eps or any(
                abs(tar.get(j,0.)-last.get(j,0.))>eps for j in tar.keys()|last.keys())
    
            for j,(first,deadline,level,alarm) in list(watch.items()):
                after=max(first,alarm+lag+2,lag+3)
                if j not in pos or k>=deadline or any(conf[t-3-lag,j]>=level for t in range(after,k+1)):
                    del watch[j]
            used={};acquisti=set()
            def fill(j,request):
                if not volume:return request
                if not obs[k,j]:return 0
                past=med[k,j]
                # Capienza nota al mattino. Il secondo limite simula la quantità eseguita.
                remaining=max(0,floor(volume*past)-used.get(j,0)) if past>0 else 0
                sent=min(abs(request),remaining)
                realized=actual[k,j]
                matched=max(0,floor(volume*realized)-used.get(j,0)) if realized>0 else 0
                return (1 if request>0 else -1)*min(sent,matched)
            if metodo=="G":assert not memo
            if registro is not None:registro.clear()
            new=reb and (volume or all(obs[k,j] for j in pos.keys()|{j for j in tar if f>0}))
            # Prezzi di vigilia mancanti: ritentare a piano ancora valido. Nessun azzeramento implicito.
            if prudente and (new or memo) and any(not np.isfinite(pc[k,j]) or pc[k,j]<=0 for j in (pos.keys()|tar.keys())):
                force=True;new=False;memo.clear();misure['attese_dati']+=1
            azione='ZRabijgu'[flags[h]]
            if new:
                union=sorted(tar.keys()|pos.keys())
                prev=cash+sum(num*pc[k,j] for j,num in pos.items())
                target={j:(floor(.95*prev*(tar.get(j,0.)*f)/pc[k,j]) if pc[k,j]>0 else 0) for j in union}
                misure['senza_pc']+=sum(1 for j in union if not pc[k,j]>0)
                pending.clear()
                for j in urgent:target[j]=0
                force=False
                last,last_f,last_cash=tar,f,plan_cash
                if minimo:
                    for j,amount in target.items():
                        old=pos.get(j,0)
                        if old>0 and amount>0 and old!=amount and abs(amount-old)*pc[k,j]<prev*.01:
                            target[j]=old
                            obslog[4]+=1
                # Nuovo piano prima dell'asta. La decisione economica precede i filtri di esecuzione.
            else:
                target=pending.copy()
            if decidi is not None and new and libero:
                if not lock:
                    lock=True
                    diff={j:(u-pos.get(j,0))*pc[k,j] for j,u in target.items()}
                    meno=[j for j in diff if j!=bm and diff[j]<0]
                    piu=[j for j in diff if j!=bm and diff[j]>0]
                    if meno and piu and sum(diff.values())>=-.05*prev:
                        a=min(meno,key=lambda j:(diff[j],j));b=max(piu,key=lambda j:(diff[j],-j))
                        # Prezzi e mediane di vigilia, nessuna lettura della realizzazione dell'asta.
                        z=(h,k,a,b,prev,-diff[a],diff[b],cash,pc[k,a]/cost[a]-1)
                        if stati is not None:stati.append((z,prima))
                        quota=decidi(z)
                        assert quota in (0.,.25,.5,.75,1.)
                        if quota<1.:
                            scade=k+5;origine=k;limiti={}
                            for l,u in target.items():
                                if l==bm:continue
                                old=pos.get(l,0)
                                limiti[l]=(old,u,old+int((u-old)*quota))
                if k<scade:
                    # Non aprire la parte di scambio congelata. Il benchmark rimane autonomo.
                    # Il limite stabilito alla prima asta vale anche per le aste di completamento.
                    for l,u in list(target.items()):
                        if l==bm:continue
                        old=pos.get(l,0)
                        iniz,tot,lim=limiti.get(l,(old,old,old))
                        if u>old and tot>iniz:oggi=max(old,min(lim,u))
                        elif u<old and tot<iniz:oggi=min(old,max(lim,u))
                        else:oggi=old
                        if attese is not None:attese.append((origine,k,l,iniz,tot,lim,old,u,oggi))
                        target[l]=oggi
                    force=True
            if r and memo and not new:
                prev=cash+sum(num*pc[k,j] for j,num in pos.items())
                for j in sorted(memo):
                    if j in urgent or j not in tar or not pc[k,j]>0:continue
                    qnew=floor(.95*prev*(tar[j]*f)/pc[k,j])
                    if qnew>pos.get(j,0):
                        if minimo and pos.get(j,0)>0 and (qnew-pos[j])*pc[k,j]<prev*.01:
                            obslog[4]+=1
                            continue
                        target[j]=qnew
                        obslog[3]+=1
            memo.clear()
            disponibili=max(0,2-len(pos))
            if vincolo:
                for j in sorted(target,key=lambda j:(-tar.get(j,0),j)):
                    if target[j]<=pos.get(j,0):continue
                    rinvia=(vincolo=='J' and j in watch) or (vincolo=='K' and j in pos and pc[k,j]<cost[j])
                    if vincolo=='X' and j not in pos:
                        if disponibili>0:disponibili-=1
                        else:rinvia=True
                    if rinvia:
                        if j in urgent:raise AssertionError
                        misure['rinvii']+=1;impediti.add(j)
                        if eventi is not None:eventi.append((k,j,"rinvio",int(target[j]),pc[k,j],pos.get(j,0)))
                        del target[j]
                        memo.add(j)
            # A questo punto non si usa né il prezzo d'asta né il suo volume.
            requests={}
            budget=cash
            if metodo!="V":
                for j in sorted(target):
                    want=target[j]-pos.get(j,0.)
                    if want<=0:continue
                    if not med[k,j]>0 or not pc[k,j]>0:
                        if r:memo.add(j)
                        obslog[1]+=1
                        continue
                    num=min(want,floor(volume*med[k,j]))
                    if num<=0:
                        if r:memo.add(j)
                        obslog[1]+=1
                        continue
                    requests[j]=(num,pc[k,j]*1.02*(1+rate))
                qty={}
                if p and requests:
                    mass=sum(u*c for u,c in requests.values())
                    ratio=min(1.,max(0.,(budget-fisso*len(requests))/mass))
                    for j,(u,c) in requests.items():
                        num=floor(u*ratio)
                        if num:
                            budget-=fisso+num*c
                            qty[j]=num
                    if ratio<1.:
                        for j in sorted(requests,key=lambda j:(-(requests[j][0]*ratio-qty.get(j,0)),j)):
                            u,c=requests[j]
                            extra=c+fisso*(j not in qty)
                            if qty.get(j,0)<u and extra<=budget:
                                qty[j]=qty.get(j,0)+1
                                budget-=extra
                    for j,(u,c) in requests.items():
                        if qty.get(j,0)<u:
                            blocked+=1
                            force=True
                            if j in qty:obslog[5]+=1
                else:
                    for j,(u,c) in requests.items():
                        amount=fisso+u*c
                        if amount<=budget:
                            budget-=amount
                            qty[j]=u
                        else:
                            blocked+=1
                            force=True
                if (raccolta is not None or azione!='Z') and new and libero and any(u<pos.get(j,0) for j,u in target.items()):
                    for j,v in list(qty.items()):
                        if v<requests[j][0] and v*pc[k,j]<=.05*prev:
                            old=pos.get(j,0);dati,size,fav=calc(h,k,prev,j,v,old)
                            misure['ammissibili']+=1
                            if raccolta is not None:raccolta.append((h,k,j,size,v,old,dati))
                            delay_it=(azione=='R' or (azione=='a' and old>0) or (azione=='b' and old==0)
                                   or (azione=='i' and j==bm) or (azione=='j' and j!=bm))
                            mu=sigma=0.;t=month[h]
                            if azione in 'gu' and fit['count'][t,0]>=24:
                                mu=(dati@fit['coeff'][t])[0]
                                sigma=fit['sig'][t] if azione=='u' else 0.
                                delay_it=(mu+sigma)*size<fisso and not (azione=='u' and fav)
                            if diario is not None:diario.append((h,k,flags[h],int(delay_it),mu,sigma,size,prev,old,j))
                            if delay_it:
                                budget+=fisso+qty.pop(j)*requests[j][1];force=True;misure['accorpate']+=1
                assert budget>=-1.e-7
                if requests:
                    assert abs(cash-budget-sum(fisso+requests[j][1]*u for j,u in qty.items()))<1e-6
                    drift=max(drift,abs(cash-budget-sum(fisso+requests[j][1]*u for j,u in qty.items())))
                    if registro is not None:registro.update(qty)
            for j in sorted(target,key=lambda j:(target[j]>pos.get(j,0.),j)):
                old=pos.get(j,0.)
                wanted=target[j]-old
                if wanted>0 and metodo!="V":
                    if j not in qty or (k,j) in escludi or not obs[k,j] or op[k,j]>pc[k,j]*1.02:
                        if j in qty:
                            obslog[0]+=1
                            if (variante=="Q" or blocca_prezzo) and obs[k,j] and op[k,j]>pc[k,j]*1.02:misure["no_riesame"]+=1
                            elif r:memo.add(j)
                        pending.pop(j,None)
                        continue
                    delta=fill(j,qty[j])
                    if delta<qty[j] or qty[j]<wanted:
                        obslog[2]+=1
                        if r:memo.add(j)
                else:delta=fill(j,wanted)
                if delta!=wanted:
                    if wanted<0:
                        pending[j]=target[j];miss+=1
                    else:partial+=1
                else:pending.pop(j,None)
                if delta==0:continue
                px=op[k,j]
                if delta>0 and old==0:
                    acquisti.add(j)
                    cost[j]=op[k,j]
                    watch.pop(j,None)
                    misure['nuovi']+=1
                if j in urgent:
                    px*=1.-slip/10000.
                    misure['uscite_coda']+=1
                fee=fisso+abs(delta*px)*rate
                if delta>0 and delta*px+fee>cash+1.e-9:
                    assert metodo=="V"
                    blocked+=1
                    continue
                used[j]=used.get(j,0)+abs(delta)
                records.append((k,j,delta,px,fee,0))
                cash-=delta*px+fee
                assert cash>=-1.e-6
                if old+delta>0:pos[j]=old+delta
                else:
                    pos.pop(j,None)
                    if j in urgent:
                        urgent.remove(j);force=True
            for j in sorted(pos):
                if j==protetto or not obs[k,j] or j in urgent:continue
                ref=op[k,j] if ingresso and j in acquisti and (singolo is None or singolo==(k,j)) else pc[k,j]
                barrier=ref*(1-dist[h,j])
                if not (op[k,j]<=barrier or 0<lo[k,j]<=barrier):
                    if vincolo=='J' and j in acquisti:
                        before=pc[k,j];oldbar=before*(1-dist[h,j])
                        if op[k,j]<=oldbar or 0<lo[k,j]<=oldbar:
                            raw=min(op[k,j],oldbar);deep=raw<=.92*before
                            watch[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(before+raw),k)
                            misure['avvisi']+=1
                            if eventi is not None:eventi.append((k,j,"avviso",int(deep),before,raw))
                    continue
                scade=-1
                raw=min(op[k,j],barrier)
                px=raw*(1-slip/10000.)
                obslog[6]+=1
                if used.get(j,0)>0:obslog[7]+=1
                if j in acquisti:
                    misure["nuovi_stop"]+=1
                    misure["nuovi_gap"]+=int(op[k,j]<=barrier)
                if eventi is not None:eventi.append((k,j,"stop_nuovo" if j in acquisti else "stop",int(op[k,j]<=barrier),ref,raw))
                num=0 if differito else fill(j,pos[j])
                if num>0:
                    fee=fisso+num*px*rate
                    records.append((k,j,-num,px,fee,1))
                    cash+=num*px-fee
                    pos[j]-=num
                if pos[j]>0:
                    urgent.add(j);pending[j]=0;delay+=1
                else:
                    pos.pop(j);pending.pop(j,None)
                force=True
                if mode[h]==0:cd=3
                deep=raw<=.92*ref
                gates[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(ref+raw),k)
            assert set(pending)<=set(pos) and urgent<=set(pending)
            misure["extra_due"]+=int(len(pos)>2)
            misure["attivi_max"]=max(misure["attivi_max"],len(pos))
            queue+=int(len(pending)>0);worst=max(worst,len(pos))
        misure['titoli_rinviati']=len(impediti)
        if vincolo=='X':assert worst<=2
        return nav,np.array(records,dtype=FILL),[partial,miss,delay,blocked,queue,len(pending),worst,*obslog,drift],misure
    return simula
