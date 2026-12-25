from ranking import *
import unica as u
m=u.m;d=u.dates;ix=u.mo[:-1]+1;outer=ix[27:];hs=ix+u.offset
assert len(outer)==55 and str(d[outer[0]].date())=='2022-04-04'
# Nessuna quotazione dell'ultima decisione o successiva per costruire i segnali.
p,a,f,gaps,skips=rolling(u.l[:hs[-1]],hs)
def day(h):return d[h-u.offset].date()
def write(tag,rows,cols):
 t=pd.DataFrame(rows,columns=cols.split() if isinstance(cols,str) else cols)
 t.insert(0,'area',m)
 t.to_csv(R/(tag+'_'+m+'.csv'),index=False)
write('fit',[[day(h),day(h-1),k,day(e),h-e,hash0] for h,(k,e,hash0) in f.items()],'piano noto gruppi ultimo_esito gap hash')
write('interni',[[day(h),day(j),k,day(e),day(y),b,c] for h,j,k,e,y,b,c in gaps],'esterno interno gruppi esito_fit esito_interno gap1 gap2')
write('candidati',[[day(h),labels[i],*v] for h in p for i,v in enumerate(p[h])],'data id a b')
write('verifiche',[[day(j),day(j+21),labels[i],a[j][0][i],a[j][2][i]] for j in a for i in range(12)],'data fine id percentile noti')
print(m,'pred',len(p),'fold',len(gaps),'skip',[day(j) for j in skips],flush=True)
rows=[];ranks=[];olds={};replay=[];score=[];eco=[];choices={}
for h in hs[27:]:
 k,avg,num=choose(a,h)
 # E. Il motore termina esattamente all'apertura che chiude l'ultimo intervallo ammesso.
 seq=np.array([j for j in p if j<=h-5])
 assert len(seq)>=13 and max(seq)<=h-5
 t=seq-u.offset;end=int(t[-1])
 metric=[]
 for i,lab in enumerate(labels):
  pairs=np.array([p[j][i] for j in seq[:-1]])
  v,orders,rec=u.run(t[:-1],pairs,end=end)
  if i in olds:
   old=olds[i]
   assert np.allclose(v[:len(old)],old,rtol=0,atol=1.e-7)
  olds[i]=v
  z=np.diff(np.log(v[t]));metric.append(z.mean())
  if h==hs[-1]:
   for j,w,b in zip(seq,seq[1:],z):eco.append([lab,day(j),day(w),b])
  replay.append([day(h),lab,len(z),day(seq[-1]),h-seq[-1],len(orders),rec['errore']])
  score.append([day(h),lab,avg[i],metric[-1]])
 k['E']=int(np.argmax(metric))
 for key,i in k.items():
  jj=p[h][i];rows.append([day(h),day(h-1),key,labels[i],*jj,*u.names[jj],num,len(seq)-1])
  choices.setdefault(key,[]).append(jj)
write('economici',eco,'id dal al log')
write('conti_interni',replay,'piano id finestre ultimo_esito gap ordini errore')
write('criteri',score,'data id percentile_media log_netto_medio')
write('selezioni',rows,'data noto metodo id a b nome1 nome2 validazioni verifica_netto')
print(m,'scelte congelate',flush=True)
# Solo ora confronto con gli output W02, valutazione e conti esterni.
old=pd.read_csv("W02/segnali.csv")
for s in ('R','N'):
 oldp=old.query('area==@m and data>="2022-04-01" and tipo==@s and offset==0')
 assert np.array_equal(oldp[['a','b']].values,np.array(choices[s]))
assert len(gaps)>0
results=[];logs=[];fills=[];daily={};starts=u.mo[27:];st=starts[0];years=(d[-1]-d[st]).days/365.2425
for key,pairs in choices.items():
 pairs=np.array(pairs)
 for sc in ['base','costi','ritardo','insieme']+(['stress'] if u.whole else []):
  v,o,rec=u.run(outer,pairs,sc)
  assert (v[:st+1]==1.e4).all()
  x=v[st:]
  dd=100*(1-x/np.maximum.accumulate(x)).max()
  g=100*np.expm1(np.log(x[-1]/1.e4)/years)
  results.append(dict(metodo=key,scenario=sc,cagr=g,dd=dd,finale=x[-1],**rec))
  for j,y in zip(starts,np.diff(np.log(v[starts]))):logs.append([key,sc,str(d[j].to_period('M')),y])
  if sc=='base':daily[key]=x
  for j in o:fills.append([key,sc,d[j['day']].date(),u.names[j['id']],j['quantity'],j['price'],j['fee'],j['stop']])
  if m=='TR' and key=='R':
   ref=pd.read_csv('W02/gestione.csv').query('variante=="R" and modello=="UNICA" and scenario==@sc').iloc[0]
   assert max(abs(ref.cagr-g),abs(ref.dd-dd),abs(ref.saldo-x[-1]),abs(ref.ordini-len(o)))<1.e-6
  if sc=='base': print(m,key,round(g,3),round(dd,3),len(o),rec['blocchi'],flush=True)
write('risultati',results,None)
write('mesi',logs,'metodo scenario mese log')
write('ordini',fills,'metodo scenario data titolo quantita prezzo costo stop')
pd.DataFrame(daily,index=d[st:]).to_csv(R/f'nav_{m}.csv',index_label='data')
# Qualità esterna. Non accedere ad alcun esito oltre il 2 novembre.
for i,h in enumerate(hs[27:]):
 ok=feature(u.l[h-127:h])[0]
 if h+21>=u.offset+len(d): continue
 y=u.l[h+21]-u.l[h];good=ok&np.isfinite(y)
 if good.sum()<=10:continue
 pct=np.full(len(y),.5);pct[good]=percentile(y[good])
 top=np.full(len(y),np.nan);top[good]=rankdata(-y[good],method='average')
 for k,v in choices.items():
  pair=v[i]
  ranks.append([day(h),day(h+21),k,int(good.sum()),int(good[pair].sum()),*pct[pair],*top[pair],len(set(pair)&set(choices['R'][i]))])
write('rango',ranks,'data fine metodo universo noti pct1 pct2 rango1 rango2 comuni')

