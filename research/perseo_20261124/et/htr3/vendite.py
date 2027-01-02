"""HTR3C. Confronto a quantità costante con il prezzo di arrivo."""
from base import *
from collections import defaultdict
def run():
 dates,cat,pc,v,ok,vol,div,med,low=load_eq()
 accr=div.cumsum(0);end=len(dates)-1
 raw=pd.read_csv(P/'richieste.csv',float_precision='round_trip')
 ctrl=pd.read_csv(out/'controlli.csv').set_index('serie')
 episodes=[];items=[];sums=[];bytype=[]
 for tag,frame in raw.groupby('serie',sort=False):
  fr,rate,slip=params(tag.split('_')[2])
  def close(group,reason,kt,mark):
   r=group[0];j=r.j;ks=r.k;id=tag+'-'+str(r.Index)
   assert r.tipo in (2,3) and r.urgente==0 and r.q>0
   stop=r.tipo==3;px=r.riferimento;rate_s=slip if stop else 0
   assert px>0 and mark>0
   cash=qty=drift=cost=ss=ent=nfills=0.
   for i,x in enumerate(group):
    assert (x.tipo==3 or x.urgente==1)==stop and x.inizio==r.inizio-qty and x.q==r.q-qty
    q=x.eseguita;gross=q*x.prezzo;net=gross-x.commissioni
    g=q*(px-x.riferimento);d=q*(accr[x.k,j]-accr[ks,j])
    ss+=q*(x.riferimento-x.prezzo);cash+=net;drift+=g;ent+=d;qty+=q
    cost+=x.commissioni;nfills+=q>0
    items.append(dict(serie=tag,id=id,strumento=r.strumento,data=x.data,tipo='stop' if stop else 'ordinaria',turno=i+1,iniziale=r.q,richiesta=x.q,eseguita=q,residua=r.q-qty,arrivo=px,riferimento=x.riferimento,prezzo=x.prezzo if q else np.nan,netto=net,attesa_prezzo=g,dividendi=d,commissioni=x.commissioni,slittamento=q*(x.riferimento-x.prezzo)))
   rem=r.q-qty
   assert (rem==0)==(reason=='chiusa') and rem>=0
   assert not (stop and reason not in ['chiusa','termine'])
   nominal=qty*px
   instant=nominal*(1-rate_s)*(1-rate)-(qty>0)
   delta=instant-cash-ent
   residuo=rem*mark
   pending=rem*(px-mark-(accr[kt,j]-accr[ks,j]))
   fixed=nfills-(qty>0);fee_diff=cost-(qty>0)-rate*nominal*(1-rate_s)
   slip_diff=ss-nominal*rate_s
   assert abs(delta-(drift-ent+slip_diff+fee_diff))<1e-6
   assert abs(nominal-cash-ent-(drift-ent+ss+cost))<1e-6
   gap=0. if stop else qty*(r.prima-px)
   assert np.isfinite(gap)
   episodes.append(dict(serie=tag,id=id,strumento=r.strumento,inizio=r.data,fine=dates[kt],tipo='stop' if stop else 'ordinaria',stato=reason,tentativi=len(group),eseguiti=int(nfills),sedute=kt-ks,q=r.q,subito=r.eseguita,vendute=int(qty),residue=int(rem),prezzo_arrivo=px,chiusura_precedente=r.prima if not stop else np.nan,valore_richiesto=px*r.q,base_venduto=nominal,netto=cash,dividendi=ent,commissioni=cost,slittamento=ss,scarto_pre_apertura=gap,movimento=drift,costo_totale=nominal-cash-ent,netto_immediato=instant,extra_fissi=fixed,extra_variabili=fee_diff-fixed,extra_slittamento=slip_diff,extra=delta,extra_pb=delta/nominal*1e4 if nominal else np.nan,residuo_marcato=residuo,movimento_residuo=pending))
  rows=frame.query("tipo!=1")
  for j,seq in rows.groupby('j',sort=False):
   current=[]
   for r in seq.itertuples():
    if current:
     prev=current[-1]
     if r.tipo==3 and r.k==prev.k:
      close(current,'passaggio_stop',r.k,r.riferimento);current=[]
     elif r.k!=prev.k+1 or r.obiettivo!=prev.obiettivo or r.tipo!=2 or r.inizio!=prev.inizio-prev.eseguita:
      t=prev.k+1
      close(current,'revisione' if t==r.k else 'non_ripresa',t,v[t,j]);current=[]
    current.append(r)
    if r.eseguita==r.q:close(current,'chiusa',r.k,r.riferimento);current=[]
   if current:close(current,'termine' if current[-1].k+1==end else 'non_ripresa',current[-1].k+1,v[current[-1].k+1,j])
  d=pd.DataFrame([x for x in episodes if x['serie']==tag])
  cc=ctrl.loc[tag]
  assert d.tentativi.sum()==cc.vendite and d.eseguiti.sum()==cc.vendite_positive
  assert abs(d.netto.sum()-cc.ricavo_netto)<.0001 and abs(d.commissioni.sum()-cc.commissioni_vendite)<.000001
  assert (d.tipo=='stop').sum()==cc.stop
  def summary(a):
   c=a.query("stato=='chiusa'");base=a.base_venduto.sum()
   b=a.query('tentativi>1');y=a.extra.where(a.extra.abs()>1.e-7,0)
   return dict(serie=tag,episodi=len(a),chiusi=len(c),chiusi_subito=(a.subito==a.q).sum(),piu_tentativi=len(b),interrotti=(a.stato!='chiusa').sum(),senza_scambio=(a.vendute==0).sum(),copertura_primo_pct=100*(a.subito*a.prezzo_arrivo).sum()/a.valore_richiesto.sum(),copertura_pct=100*base/a.valore_richiesto.sum(),valore_richiesto=a.valore_richiesto.sum(),base_venduto=base,ricavo=a.netto.sum(),dividendi=a.dividendi.sum(),commissioni=a.commissioni.sum(),slittamento=a.slittamento.sum(),scarto_pre_apertura=a.scarto_pre_apertura.sum(),movimento=a.movimento.sum(),costo_totale=a.costo_totale.sum(),totale_pb=a.costo_totale.sum()/base*1.e4,extra_fissi=a.extra_fissi.sum(),extra_variabili=a.extra_variabili.sum(),extra_slittamento=a.extra_slittamento.sum(),extra=y.sum(),extra_pb=y.sum()/base*1.e4,aggravi=(y>0).sum(),benefici=(y<0).sum(),costi_lordi=y.clip(lower=0).sum(),benefici_lordi=-y.clip(upper=0).sum(),peggiore=y.max(),migliore=y.min(),senza_peggiore=y.sum()-y.max(),extra_chiuse=c.extra.sum(),entro_5=(c.sedute<5).sum(),oltre_5=(c.sedute>=5).sum(),max_attesa=c.sedute.max(),residuo_terminale=a.loc[a.stato=='termine','residuo_marcato'].sum())
  sums.append(summary(d))
  for col in ['tipo','stato']:
   for typ,part in d.groupby(col):
    if part.base_venduto.sum()>0:bytype.append(dict(raggruppamento=col,classe=typ,**summary(part)))
 write(pd.DataFrame(sums),out/'esiti.csv');write(pd.DataFrame(bytype),out/'classi.csv')
 a=pd.DataFrame(episodes);a.sort_values(['serie','inizio','id']).to_csv(P/'episodi.csv',index=False)
 pd.DataFrame(items).to_csv(P/'tentativi.csv',index=False)
 print(sums[0])
 print(a.query("serie=='TR_Z_c1_G7'").groupby(['tipo','stato'])[['extra','movimento','commissioni','slittamento','dividendi']].sum().round(2).to_string())
if __name__=='__main__':run()
