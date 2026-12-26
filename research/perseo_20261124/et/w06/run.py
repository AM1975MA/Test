from conti import *
# Portafogli con le scelte storiche D2. Regole di volatilità dal primo piano 2022.
hist={};groups={};hb={}
for code in models:
 g=history(code)
 ref='UNICA' if code=='U' else code
 assert np.array_equal(g[2],Z[ref+'_w'])
 keys=[]
 for v in levels:
  key='H_'+code+'_'+str(v);keys.append(key)
  r=ratio(g,v);hist[key]=(g,r);hb[key]=code!='U'
  y=report(key,g,r,'D',hb[key])
  if v==0:assert np.array_equal(y,Z[ref+'_nav'])
  report('HW_'+code+'_'+str(v),g,r,'W',hb[key])
 groups['H_'+code+'_WF']=keys
 for h,sig,b in zip(g[0],g[5],g[4][:,g[0]].T):expos.append([m,code,dates[h],sig,*b])
 if code!='U':report('H_'+code+'_stop55',g,one,'D')
 report('H_'+code+'_fresh',history(code,reset=mo[27]),one,'D',code!='U')
choicesH=select(hist,groups,'D',hb)
for key,sel in choicesH.items():
 g=hist[sel[0]][0];a=one.copy()
 for j,label in enumerate(sel,37):
  # Un solo coefficiente scelto per mese. Ogni revisione usa solo volatilità precedente.
  start=g[0][g[0]>=mo[j]][0];nxt=g[0][g[0]>=mo[j+1]]
  sl=slice(start,nxt[0] if len(nxt) else n);a[sl]=hist[label][1][sl]
 y=report(key,g,a,'D',hb[sel[0]],check=True)
 report(key.replace('H_','HW_'),g,a,'W',hb[sel[0]])
print(m,'storico OK',flush=True)
# Ripartenza comune e conto locale. Confronto di peso puro, stop fisso per tutti.
library={};outer={};groups={};models0=['U','E0013','E0414']
for li,tag in enumerate(['R','R01','R1']):
 for code in models0:
  pp=R['pair'][:,li];g=local(I,pp,code);g0=local(I,pp,code,mo[27]);keys=[]
  for v in levels:
   key=tag+'_'+code+'_'+str(v);keys.append(key)
   library[key]=g,ratio(g,v);outer[key]=g0,ratio(g0,v)
   if li==0:report(key,g0,ratio(g0,v))
  if li==0:
   groups[tag+'_'+code+'_WF']=keys
   if code!='U':report(tag+'_'+code+'_frenoD2',g0,one,'W',True)
   for h,sig,b in zip(g[0],g[5],g[4][:,g[0]].T):expos.append([m,tag+code,dates[h],sig,*b])
groups['L_lambda']=[k for k in library if k.endswith('_U_0')]
groups['L_pesi']=[k for k in library if k.startswith('R_') and k.endswith('_0')]
groups['L_tutto']=list(library)
res=select(library,groups,'W',dict.fromkeys(library,False))
for key,sel in res.items():
 g=combine(sel,outer)
 report(key,g,one,check=True)
 if key=='R_U_WF':
  exp=pd.read_csv('W05/'+m+'/decisioni.csv.gz').query('id==0').D3
  assert [int(t.split('_')[-1]) for t in sel]==[0 if k=='R' else int(k[1:]) for k in exp]
  ref=pd.read_csv('W05/sintesi.csv').query("area==@m and gruppo=='intero' and caso=='base' and codice=='D3'").iloc[0]
  assert abs(series[key+'_0'][-1]-ref.finale)<.01
lib2={};groups2={}
for code in models[1:]:
 keys=[]
 for v in levels:
  key='A_'+code+'_'+str(v);keys.append(key)
  old='R_'+code+'_'+str(v)
  lib2[key]=library[old]
  g,r=outer[old];report(key,g,r,'W','fit')
 groups2['A_'+code+'_WF']=keys
res2=select(lib2,groups2,'W',dict.fromkeys(lib2,'fit'))
for key,sel in res2.items():
 goal=combine(['R'+k[1:] for k in sel],outer)
 report(key,goal,one,'W','fit',check=True)
print(m,'annidamento OK' ,flush=True)
# Confronti incrociati. Stesso calendario mensile per il confronto sui nomi a pesi 50/50.
pp=R['pair'][-55:,0];tt=I[-55:];pre=pd.Index(names).get_indexer(orig[['a','b']].values.ravel()).reshape(-1,2)
assert (pre>=0).all()
post=Z['plan'][Z['pair'][:,0]<c,:2].astype('i8')
assert (pre!=post).sum()==int(4*(m=='TR'))
pairdiff=[]
for d,origp,rp in zip(dates[tt],pre[monthly][-55:],pp):pairdiff.append([m,d,*names[origp],*names[rp],len(set(origp)&set(rp))])
pd.DataFrame(pairdiff,columns='area data origine1 origine2 locale1 locale2 comuni'.split()).to_csv(P/(m+'_coppie.csv'),index=False)
for phase,nm in [('pre',pre),('post',post)]:
 for keep,ii in [('T',np.ones(len(K),bool)),('M',monthly)]:
  ix=K[ii];p=nm[ii]
  for code in models:
   g=local(ix,p,code,mo[27]);report('C_'+phase+keep+'_'+code,g,one)
  report('C_'+phase+keep+'_pari',simple(ix[-len(ix[ix>=mo[27]]):],p[ix>=mo[27]]),one,plain=True)
  gg=local(ix,p,'U')
  report('C82_'+phase+keep,gg,one)
# Stessa data eseguibile per i due ranking. Se il piano storico è successivo si ritardano entrambi.
a=np.maximum(tt,K[monthly][-55:]);assert (a<mo[28:]).all()
for code,p in [('storico',pre[monthly][-55:]),('ridge',pp)]:
 report('N_'+code,simple(a,p),one,plain=True)
 report('G_'+code,local(a,p,'U'),one)
 report('G_'+code+'_senzaTrail',local(a,p,'U',protect=False),one)

# Per isolare le protezioni mantenere i pesi di formazione e la riserva.
 un=local(a,p,'U',protect=False);report('G_'+code+'_soloPesi',un,one,plain=True)
 report('G_'+code+'_D2',local(a,p,'U'),one,'D')
print(m,'componenti OK',flush=True)
for path,data,cols in [('risultati',rows,'area regola stress mesi CAGR DD inizio fine ordini stop costi'),('controlli',audit,'area regola stress n tipo'),('interni',logs,'area candidato decisione fine saldo dd'),('scelte',choices,'area regola decisione fine scelto distanza'),('fattori',expos,'area modello giorno sigma R V15 V18 V21')]:
 pd.DataFrame(data,columns=cols.split()).to_csv(P/(m+'_'+path+'.csv'),index=False)
np.savez_compressed(P/(m+'_ordini.npz'),**orders)
np.savez_compressed(P/(m+'_nav.npz'),date=dates.values,mo=mo,**series)
