"""HTR2D2. Percorsi aggiuntivi a parità di stato di partenza."""
import prove as t
from comune import *
t.hold=[];t.details=[];t.logs={};t.tc=[];t.traces={}
a=pd.read_csv(P/'tutti.csv').set_index(['area','gruppo','modello','scenario','prova'])
res=[];extra=[];details=[];allcontrols=[];alltraces={}
for m in ('TR','USA','EU'):
 t.m=m;e=area(m,True)
 for g in groups:
  book=state(e,g);t.book=book
  for model in ['Z','I150']:
   for sc in scens:
    fr=scens[sc][1]
    for combo in ('G7','QD'):
     case='P' if combo=='G7' else 'QDP'
     kind='Q' if combo=='QD' else 'med'
     cap=e['caps'][fr,kind]
     assert cap[:60].max()==0
     for base in ('inizio_libero','attesa_60'):
      if base=='inizio_libero':
       cap[:60]=1e14
       z=t.summary(e,g,model,sc,case);cap[:60]=0.
       ctl=a.loc[(m,g,model,sc,combo)]
       if g=='FULL':
        tag='_'.join([m,model,sc,case])
        allcontrols.append((tag,z['finale']))
        log=t.logs[tag]
        if combo=='G7':np.testing.assert_allclose(log[:61],book[sc+model][:61],rtol=0,atol=2e-8)
        if m=='TR':
         alltraces[tag+'_libero']=t.traces[tag];alltraces[tag+'_libero_eseguiti']=t.traces[tag+'_eseguiti']
        extra.append(dict(area=m,gruppo=g,modello=model,scenario=sc,prova=case,controllo=combo,finale=z['finale'],cassa=z['cassa'],diritti=z['diritti'],quote=z['quote'],aperti_finali=z['aperti_finali']))
       tr=z
      else:
       saved=cap[60:].copy()
       cap[60:]=1e14
       ctl=t.summary(e,g,model,sc,case);cap[60:]=saved
       tr=a.loc[(m,g,model,sc,case)]
      res.append(dict(area=m,gruppo=g,modello=model,scenario=sc,prova=case,avvio=base,controllo=ctl['finale'],saldo=tr['finale'],delta=tr['finale']-ctl['finale'],delta_pct=100*(tr['finale']/ctl['finale']-1),calo_base=ctl['calo'],calo=tr['calo'],peso_medio_base=ctl['esposizione'],peso_medio=tr['esposizione'],uscite_base=ctl['incomplete'],uscite=tr['incomplete'],residuo_base=ctl['ponderato_pct'],residuo=tr['ponderato_pct'],primo_scarto=tr['primo_scarto']))
 print(m,len(res),flush=True);del e
b=pd.DataFrame(res);b.to_csv(P/'pari.csv',index=False)
v=b.query("gruppo=='FULL'").drop(columns=['gruppo','primo_scarto'])
w=b.query("gruppo!='FULL'").copy();w['entrambi']=(w.delta>1e-7)&(w.residuo<w.residuo_base-1e-9)
x=w.groupby(['area','modello','scenario','prova','avvio']).agg(mediana_pct=('delta_pct','median'),saldo_superiore=('delta',lambda s:(s>1e-7).sum()),saldo_inferiore=('delta',lambda s:(s< -1e-7).sum()),entrambi=('entrambi','sum'))
w['diff']=w.residuo-w.residuo_base
x['residuo_minore']=w.groupby(['area','modello','scenario','prova','avvio'])['diff'].apply(lambda x:(x< -1e-9).sum())
r=v.merge(x.reset_index(),on=['area','modello','scenario','prova','avvio'])
r.to_csv(out/'pari.csv',index=False,float_format='%.10g')
np.savez_compressed(P/'tracce_pari.npz',**alltraces)
pd.DataFrame(extra).to_csv(P/'fine_pari.csv',index=False)
print(r.query("modello=='Z' and ((area=='TR' and prova=='P') or (scenario=='c1' and avvio=='inizio_libero'))")[['area','scenario','prova','avvio','controllo','saldo','delta_pct','uscite_base','uscite','residuo_base','residuo','saldo_superiore','residuo_minore','entrambi']].round(2).to_string(index=False))
