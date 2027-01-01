"""HTR1. Eseguire dal percorso di replica. I file in privati non vanno pubblicati."""
import numpy as np,pandas as pd,ctypes as ct,subprocess
from pathlib import Path
assert __debug__
def load(path):
 with np.load(path) as a:return dict(a)
s=Path('rapido.cpp').read_text()
def mod(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
mod(' M pos,pending,last;', ''' int nt=0;
 auto trace=[&](int k,int j,int kind,double held,double want,double sent,double done,double used,double px,int urgent){
 assert(nt<64*n);double* a=countlog+1+10*nt++;
 a[0]=k;a[1]=j;a[2]=kind;a[3]=held;a[4]=want;a[5]=sent;a[6]=done;a[7]=used;a[8]=px;a[9]=urgent;
 };
 M pos,pending,last;''')
mod('if(qty.count(j))memo.insert(j);pending.erase(j);continue;', '''trace(k,j,1,old,want,get(qty,j),0,get(used,j),op[row+j],0);
          if(qty.count(j))memo.insert(j);pending.erase(j);continue;''')
mod('if(delta==0)continue;', '''if(want!=0)trace(k,j,want>0?1:2,old,abs(want),want>0?qty[j]:abs(want),abs(delta),get(used,j),op[row+j],urgent.count(j));
      if(delta==0)continue;''')
mod('if(v>0){save','trace(k,j,3,pos[j],pos[j],pos[j],v,get(used,j),raw,0);if(v>0){save')
mod('countlog[k]=pos.size();','countlog[0]=nt;')
Path('traccia.cpp').write_text(s)
subprocess.run('g++ -O3 -ffp-contract=off -std=c++17 -fPIC -shared traccia.cpp -o traccia.so'.split(),check=True)
f=ct.CDLL('./traccia.so').run
f.argtypes=[ct.c_int]*4+[ct.c_double]*4+[ct.c_void_p]*23; f.restype=ct.c_int
e=load('sim8/TR_mercato.npz');p=load('g7priv/TR_FULL_piani.npz');ref=load('g7priv/TR_FULL_libro.npz');stress=load('g7priv/TR_stress.npz')
n,N=e['op'].shape;bm=int(e['bm']);dates=pd.DatetimeIndex(e['days']);ix=np.arange(n)
a=[np.ascontiguousarray(e[k],np.uint8 if k=='ok' else float) for k in ('op','lo','pc','ok','conf','med','div','vol','gap','ud1','uneg','recovery','cooldown_rule')]
assert [v.shape for v in a]==[(n,N)]*4+[(n-2,N)]+[(n,N)]*4+[(n,)]*4
b=load('corretto/calc/TR_piani.npz');old=load('storico/calc/TR_piani.npz')
for k in ('mode','cap','shock','br'):np.testing.assert_array_equal(old['FULL_'+k],b['FULL_'+k])
base=load('base6/work/W31/privato/distanze/FULL_I.npz')['TR'][:,:N]
dist=np.where(b['FULL_br'][:,None],base,.055)
p['H0j']=np.r_[old['ix'],N,N+1][old['FULL_ids']];p['H0w']=old['FULL_w'];p['H0q']=p['Hq']
cat=pd.read_csv('origin/W17/privato/universo.csv').query("market=='TR'").reset_index(drop=True)
with np.load('work/conto_TR/assi.npz') as z:np.testing.assert_array_equal(cat.ticker,z['names']);np.testing.assert_array_equal(dates.values,z['dates'])
raw=load('work/conto_TR/barre.npz')['raw']
R=load('base109/TR.npz')
np.testing.assert_array_equal(R['names'],cat.ticker)
index=pd.DatetimeIndex(R['dates']).get_indexer(dates)
assert (index>=0).all()
def run(model,lag,pc):
 frac=pc/100
 w=[np.ascontiguousarray(t,'i' if i==0 else float) for i,t in enumerate([p[model+'j'],p[model+'w'],b['FULL_mode'],dist,b['FULL_cap'],b['FULL_shock'],p[model+'q']])]
 assert [x.shape for x in w]==[(n,2),(n,2),(n,),(n,N),(n,),(n,),(n,2)]
 nav=np.zeros(n);od=np.zeros((n*16,6));cnt=np.zeros(1+64*n*10)
 t=f(n,N,bm,lag,frac,.0015,.001,.01,*[i.ctypes.data for i in a+w+[nav,od,cnt]])
 od=od[:t];assert t>0
 token='c'+str(lag)+model
 test=(pc==10 and model!='H0') or model=='Z'
 if test:
  db=ref if pc==10 else stress
  if pc!=10:token='c'+str(lag)+'entrambi1Z'
  np.testing.assert_array_equal(od,pd.DataFrame(db[token+'o']).values)
  np.testing.assert_allclose(nav,db[token],atol=2e-8,rtol=0)
 x=pd.DataFrame(cnt[1:1+10*int(cnt[0])].reshape(-1,10),columns='k j tipo posizione desiderate richieste eseguite usate riferimento urgente'.split()).astype({c:int for c in 'k j tipo posizione desiderate richieste eseguite usate urgente'.split()})
 k=x.k.to_numpy();j=x.j.to_numpy();buy=x.tipo==1;stop=x.tipo==3;traded=x.eseguite>0;pt=x.richieste>0
 x['data']=dates[k];x['data_piano_consultato']=dates[k-lag];x['isin']=cat.ticker.to_numpy()[j];x['simbolo']=cat.symbol.to_numpy()[j]
 x['mediana']=e['med'][k,j];x['volume']=e['vol'][k,j];x['osservata']=e['ok'][k,j]
 x['oltre_limite']=buy&(e['op'][k,j]>1.02*e['pc'][k,j])
 within=pt&x.osservata&~x.oltre_limite
 before=np.where(within,np.minimum(x.richieste,np.maximum(0,np.floor(frac*x.mediana.fillna(0))-x.usate)),0)
 done=np.minimum(before,np.maximum(0,np.floor(frac*x.volume.fillna(0))-x.usate))
 np.testing.assert_array_equal(done,x.eseguite)
 x['prima_consuntivo']=before;x['taglio_consuntivo']=before-x.eseguite
 x['stato']=np.select([~pt,~x.osservata,x.oltre_limite,~traded,x.eseguite<x.richieste],['non inviata','senza apertura','oltre limite','capienza zero','parziale'],'completa')
 x['prezzo']=np.nan;x['costo']=0.
 x.loc[traded,'prezzo']=od[:,3];x.loc[traded,'costo']=od[:,4]
 np.testing.assert_array_equal(x.loc[traded,['k','j']],od[:,:2])
 np.testing.assert_array_equal(np.where(buy,1,-1)[traded]*x.eseguite[traded],od[:,2])
 np.testing.assert_array_equal((stop[traded]).astype(int),od[:,5])
 np.testing.assert_allclose(od[:,3],(x.riferimento*np.where(stop|x.urgente.eq(1),.999,1))[traded],rtol=0,atol=1e-10)
 np.testing.assert_allclose(1+np.abs(od[:,2]*od[:,3])*.0015,od[:,4],rtol=0,atol=1e-10)
 x['euro']=x.eseguite*x.prezzo.fillna(0.)
 x['quotazione']=pd.to_datetime(cat.listing).to_numpy()[j]
 x['prima_barra']=pd.to_datetime(cat.prima).to_numpy()[j]
 x['pagina_catalogo']=cat.pagina_tr.to_numpy()[j];x['conferma_broker']='non documentata'
 o,l,h,c,v,d,sp,obs=raw[k,j,:].T
 x['barra_valida']=(obs==1)&(v>0)&(o>0)&(c>0)&(l>0)&(h>=l)&(o>=l-1e-6)&(o<=h+1e-6)&(c>=l-1e-6)&(c<=h+1e-6)
 x['fuori_barra']=traded&x.barra_valida&((x.prezzo<l-1e-6)|(x.prezzo>h+1e-6))
 x['lista_tardiva']=x.quotazione.isna()|(x.quotazione>x.data)|x.prima_barra.isna()|(x.prima_barra>x.data)
 x['volume_pct']=100*x.eseguite/np.where(v>0,v,np.nan)
 x['supera_1']=x.eseguite>np.floor(.01*v)
 x['sopra_uno']=x.eseguite>np.floor(.01*np.minimum(v,x.mediana))
 x['indice']=x.j==bm
 x['senza_chiusura_precedente']=~np.isfinite(R['close'][index[k]-1,j])
 x['senza_chiusura_prima_segnale']=~np.isfinite(R['close'][index[k-lag]-1,j])
 if model=='Z' and pc==10:
  z=load('g7priv/TR_c'+str(lag)+'Z_ordini.npz')
  for aa,bb in [('k','k'),('j','j'),('q','richieste'),('buy','eseguite')]:np.testing.assert_array_equal(z[aa],x.loc[buy&pt,bb])
 key=dict(modello=model,ritardo=lag,limite=pc)
 for typ,grp in x.groupby('tipo'):
  sent=grp[grp.richieste>0];fil=sent[sent.eseguite>0]
  ops.append(dict(**key,lato=['','acquisto','vendita','stop'][typ],intenzioni=len(grp),richieste=len(sent),complete=sum(sent.stato=='completa'),parziali=sum(sent.stato=='parziale'),zero=sum(sent.eseguite==0),oltre_limite=sent.oltre_limite.sum(),no_open=(~sent.osservata).sum(),zero_capienza=sum(sent.stato=='capienza zero'),urgenti=sent.urgente.sum(),tagli_consuntivo=sum(sent.taglio_consuntivo>0),quote_richieste=sent.richieste.sum(),quote_eseguite=sent.eseguite.sum(),quote_tagliate=sent.taglio_consuntivo.sum(),euro=fil.euro.sum(),costi=fil.costo.sum(),fuori_barra=fil.fuori_barra.sum(),incompleti=sent.eseguite.lt(sent.richieste).sum()))
  assert ops[-1]['complete']+ops[-1]['parziali']+ops[-1]['zero']==len(sent)
 tag=f'{model}_{lag}_{pc}'
 x.to_csv(f'privati/{tag}.csv',index=False)
 kk,jj=od[:,:2].astype(int).T
 lots=np.zeros((n,N));np.add.at(lots,(kk+1,jj),od[:,2]);np.cumsum(lots,axis=0,out=lots)
 assert lots.min()>=0
 cash=10000.-np.r_[0,np.cumsum(np.bincount(kk,weights=od[:,2]*od[:,3]+od[:,4],minlength=n))[:-1]]
 rights=(e['div']*lots).sum(1).cumsum();mv=lots*e['op'];val=mv.sum(1)
 error=abs(cash+rights+val-nav).max();assert error<2e-7 and cash.min()>-1e-6
 paths[tag]=nav
 last=[]
 for mt,end in enumerate(e['mo'][1:]):
  st=end-4;left=lots[st].copy();cc=cash[st];rr=rights[st]
  for day in range(st,end+1):
   if day>st:rr+=left@e['div'][day]
   room=np.floor(frac*np.minimum(e['med'][day],e['vol'][day]))
   qty=np.minimum(left,np.where(e['ok'][day]&np.isfinite(room)&(room>0),room,0))
   cc+=np.sum(qty*e['op'][day]*.9985-(qty>0));left-=qty
  rest=left@e['op'][end];last.append(dict(**key,inizio=dates[st].date(),fine=dates[end].date(),cassa=cc,diritti=rr,residuo=rest,totale=rest+cc+rr,percentuale=100*rest/(rest+cc+rr),linee=(left>0).sum()))
 exits.extend(last)
 tr=x[traded];cashonly=last[-1]
 rows.append(dict(**key,finale=nav[-1],cassa_finale=cash[-1],diritti_finali=rights[-1],quote_finali=val[-1],errore_max=error,confronto_G7=test,eseguiti=len(tr),ISIN=tr['isin'].nunique(),costi=tr.costo.sum(),controvalore=tr.euro.sum(),oltre_1pct_seduta=tr.supera_1.sum(),euro_oltre_1pct_seduta=tr.loc[tr.supera_1,'euro'].sum(),oltre_1pct_minimo=tr.sopra_uno.sum(),euro_oltre_1pct_minimo=tr.loc[tr.sopra_uno,'euro'].sum(),ordini_tagliati=(x.taglio_consuntivo>0).sum(),barre_valide=tr.barra_valida.sum(),fuori_barra=tr.fuori_barra.sum(),anomalia_listino=tr.lista_tardiva.sum(),senza_pagina=tr.pagina_catalogo.isna().sum(),senza_chiusura_precedente=tr.senza_chiusura_precedente.sum(),conferme_broker=0,controvalore_provato=0,uscite_incomplete=sum(r['residuo']>0 for r in last),max_residuo=max(r['percentuale'] for r in last),uscita_cassa=cashonly['cassa'],uscita_residuo=cashonly['residuo'],uscita_diritti=cashonly['diritti'],uscita_totale=cashonly['totale']))
 if test:
  tb=pd.read_csv('g7/conti.csv') if pc==10 else pd.read_csv('g7/capienze.csv')
  v=(tb[tb.area.eq('TR')&tb.gruppo.eq('FULL')&tb.scenario.eq('c'+str(lag))&tb.modello.eq(model)]) if pc==10 else tb.query("area=='TR' and modello=='Z' and tipo=='entrambi' and limite==1 and ritardo==@lag")
  assert len(v)==1
  for s1,s2 in [('incomplete','uscite_incomplete'),('residuo_max','max_residuo'),('finale','finale')]+([('uscita_cassa','uscita_cassa'),('residuo_finale','uscita_residuo')] if pc==10 else []):
   assert abs(v[s1].iloc[0]-rows[-1][s2])<1e-5
 return nav
paths={};rows=[];ops=[];exits=[]
for lag in (1,2):
 for pc in (10,1):
  for m in ['H','Z','H0']:run(m,lag,pc)
for name,table in [('conti',rows),('richieste',ops),('uscite',exits)]:pd.DataFrame(table).to_csv('risultati/'+name+'.csv',index=False)
pd.DataFrame(paths,index=dates).to_csv('privati/valori.csv',index_label='data')
print(pd.DataFrame(rows)[['modello','ritardo','limite','finale','eseguiti','uscite_incomplete','ordini_tagliati','fuori_barra']].to_string(index=False))
