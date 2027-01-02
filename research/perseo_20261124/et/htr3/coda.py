"""HTR3D. Raccordo fra lo stop e il tentativo di smobilizzo finale."""
from base import *
def run():
 dates,cat,pc,v,ok,vol,div,med,low=load_eq()
 ep=pd.read_csv(P/'episodi.csv',float_precision='round_trip')
 cash=pd.read_csv(out/'controlli.csv').set_index('serie')
 sums=pd.read_csv(out/'esiti.csv').set_index('serie')
 ids=cat.set_index('symbol',drop=False)
 prices={};result=[];sales=[];check=[];errs=[]
 def get(sym):
  if sym not in prices:
   with zipfile.ZipFile(next(Path('../verify').glob('OLC108*.zip'))) as arc:
    bars=pd.read_csv(arc.open('OLC108/data/prices/'+sym+'.csv.gz'),compression='gzip').set_index('date')
    prices[sym]=bars
  return prices[sym]
 for case,fn,det in [('G7','smobilizzo','vendite_finali'),('P','vendite_pari','dettaglio_pari')]:
  data=pd.read_csv(H/(fn+'.csv'),float_precision='round_trip').query('prova==@case')
  flows=pd.read_csv(H/(det+'.csv'),float_precision='round_trip')
  for (model,sc),daily in data.groupby(['modello','scenario'],sort=False):
   fr,rate,slip=params(sc);short=f'TR_{model}_{sc}_{case}';tag=short+('_libero' if case=='P' else '')
   assert len(daily)==9 and daily.iloc[0].data==dates[-1]
   a=flows.query("serie==@short")
   initial=a[a.data==dates[-1]].set_index('simbolo').inizio.to_dict();left=initial.copy()
   openstop=ep.query("serie==@tag and stato=='termine'")
   assert len(openstop)<=1
   c=cash.loc[tag,'cassa'];d=cash.loc[tag,'diritti'];err=0
   if len(openstop):
    r=openstop.iloc[0];symbol=r.strumento
    assert r.tipo=='stop' and r.inizio==dates[-2] and left[symbol]==r.residue
    px=r.prezzo_arrivo;net=r.netto;num=r.vendute;accr=r.dividendi
    assert div[-1,cat.index[cat.symbol==symbol][0]]==0
    assert r.eseguiti<=1 and abs(r.extra)<1.e-7
    first=None
   for z in daily.itertuples():
    value=0;day=z.data;ix=z.apertura
    sub=a[a.data==day]
    assert set(sub.simbolo)=={sym for sym,q in left.items() if q}
    for x in sub.itertuples():
     s=x.simbolo;bar=get(s).loc[day]
     assert bar.observed and bar.split_ratio==1 and bar.high>=bar.open>=bar.low>0
     assert x.inizio==left[s] and x.fine==x.inizio-x.vendute
     assert x.urgente==bool(len(openstop) and s==symbol)
     assert x.volume==bar.volume and x.vendute==min(left[s],int(fr*min(x.storico,bar.volume)))
     if ix>1:d+=left[s]*bar.dividend
     else:
      j=cat.index[cat.symbol==s][0]
      assert abs(v[-1,j]-bar.open)<1e-8 and abs(med[-1,j]-x.storico)<1.e-6
     gross=x.vendute*bar.open*(1-slip*x.urgente)
     assert abs(gross-x.controvalore)<1e-7
     got=gross*(1-rate)-(x.vendute>0)
     c+=got;left[s]=x.fine;value+=bar.open*x.fine
     if x.urgente:
      if ix>1:accr+=x.inizio*bar.dividend
      num+=x.vendute;net+=got
      if x.fine==0:first=ix
      sales.append(dict(serie=tag,data=day,strumento=s,primo_stop=r.inizio,iniziali=r.q,prima=x.inizio,limite_storico=x.storico,volume=x.volume,capacita=int(fr*min(x.storico,x.volume)),eseguite=x.vendute,resto=x.fine,netto=got))
    err=max(err,abs(value-z.residuo),abs(c-z.cassa),abs(d-z.diritti),abs(c+d+value-z.totale))
    if len(openstop):
     rem=left[symbol];assert rem+num==r.q
     mark=rem*get(symbol).loc[day].open
     instant=num*px*(1-slip)*(1-rate)-(num>0)
     # Gli eventuali nuovi dividendi sul residuo richiederebbero separazione per lotto.
     assert accr==0
     realized=instant-net
     delta_mark=rem*px-mark
     gap=r.q*px*(1-slip)*(1-rate)-1-net-mark
     assert abs(gap-(realized+delta_mark-rem*px*(slip+rate-slip*rate)-(num==0)))<1.e-6
     check.append(dict(serie=tag,apertura=ix,data=day,cassa_portafoglio=c,quote_portafoglio=value,totale_portafoglio=c+d+value,extra_venduto_stop=realized,prezzo_residuo_effetto=delta_mark,valore_residuo_stop=mark,extra_con_residuo_stop=gap,extra_venduto_intera_serie=sums.loc[tag,'extra']+realized,extra_con_residuo_intera_serie=sums.loc[tag,'extra']+gap,completa=int(rem==0)))
     result.append(dict(**check[-1],id=r.id,strumento=symbol,livello_teorico=px,q_stop=r.q,subito=r.vendute,vendute_cumulate=num,netto_vendite_stop=net,residuo_q=rem,apertura_chiusura=first))
   assert err<1.e-5,(tag,err)
   errs.append(dict(serie=tag,giorni=len(daily),scarto_massimo=err))
 a=pd.DataFrame(result);write(pd.DataFrame(check),out/'stop_finale.csv');write(pd.DataFrame(errs),out/'verifica_coda.csv')
 write(pd.DataFrame(sales),P/'ordini_coda.csv');write(a,P/'stop_prolungato.csv')
 assert len(check)==72 and sum(x['giorni'] for x in errs)==144
 b=pd.DataFrame(sales);count=0
 for (model,sc),grp in b.groupby([b.serie.str.split('_').str[1],b.serie.str.split('_').str[2]]):
  left=grp[grp.serie.str.endswith('G7')];right=grp[grp.serie.str.endswith('libero')]
  q=right.iloc[0].prima
  for x,y in zip(left.itertuples(),right.itertuples()):
   assert x.data==y.data and x.capacita==y.capacita
   q-=min(q,x.capacita);assert q==y.resto;count+=1
 print(len(errs),max(x['scarto_massimo'] for x in errs),count)
 print(a.query("serie in ['TR_Z_c1_G7','TR_Z_c1_P_libero'] and apertura in [5,7,9]")[['serie','apertura','vendute_cumulate','residuo_q','extra_venduto_stop','prezzo_residuo_effetto','extra_con_residuo_stop','extra_venduto_intera_serie','extra_con_residuo_intera_serie']].round(2).to_string(index=False))
if __name__=='__main__':run()
