from pathlib import Path
src=Path('eq16/conti.py').read_text()
src=src[:src.index('pd.DataFrame(fills0')]
src=src.replace("R=Path('eq16');T16=Path('tmp16')","R=Path('eq17');T16=Path('tmp17')")
src=src.replace("T16/k/'plans_TR_D.npz'","(Path('tmp16') if k in 'HC' else T16)/k/'plans_TR_D.npz'").replace("for k in 'HC'","for k in 'HCQFG'")
src=src.replace("for tag in 'HC':","for tag in 'C':").replace("z=np.load('tmp12/barre.npz')","z=np.load(barfile)")
src=src.replace("for rule in ['H','C','NO','DOPPIO','H0','C0','NO0','DOPPIO0']:","for rule in rules:")
src=src.replace("touched=np.flatnonzero(np.any((plans[tag][:,:,6]+plans[other][:,:,6])>0,axis=0))","touched=range(106)")
src=src.replace("   for j in np.flatnonzero((plans[tag][:,e,6]+plans[other][:,e,6])>0):","   ref=rule if rule in 'HCQFG' else 'H'\n   for j in np.flatnonzero((plans[tag][:,e,6]+plans[ref][:,e,6])>0):")
src=src[:src.index('    after=orig')]+'''    if rule in ['TIENI','CASSA','COMPRA']:
     if e not in [89,101]:continue
     sw=h if plans['H'][j,e,6] else c
     anchor=orig[e]
     assert len(set(sw)&set(anchor))==1
     if plans['H'][j,e,6] and plans['C'][j,e,6]:assert set(h)==set(c)
     after=anchor if rule=='TIENI' else sw if rule=='COMPRA' else np.array([next(iter(set(sw)&set(anchor))),1848])
    else:after=at(rule,j,e)
'''+src[src.index('    if set(before)'):]
src=src.replace('a[a==old+1]=new+1','a[a==old+1]=new+1 if new!=1848 else 0')
src=src.replace("for start in ([0,48] if j==90 else [0]):","for start in [0,48]:").replace("if start==0 and rule==tag:","if start==0 and rule==tag and version=='origine':")
src=src.replace("if rule==tag and start==0:","if start==0:").replace("fills0.append([tag,","fills0.append([version,rule,")
src=src.replace('row.update(catena=tag','row.update(catena=version').replace('windows.append([tag,','windows.append([version,')
src=src[:src.index('    old,=set(before)')]+'''    # Riporta le gambe alla posizione di U109. Tra due sostituzioni diverse possono cambiare entrambi i nomi.
    def refmap(pair):
     x=set(orig[e]);y=set(pair)
     if x==y:return {v:v for v in x}
     assert len(x-y)==len(y-x)==1,(x,y,e,j)
     return {**{v:v for v in x&y},next(iter(x-y)):next(iter(y-x))}
    prev=refmap(before);nxt=refmap(after);baseids=ids.copy();basea=a.copy()
    for leg in prev:
     old=prev[leg];new=nxt[leg]
     ids[baseids==old]=new
     a[basea==old+1]=new+1 if new!=1848 else 0
'''+src[src.index('    assert (np.sort(ids,axis=1)==np.sort(after)'):]
src=src.replace('\nexec(code)', '''\nif version=='volume':
 code=code.replace('ok=opening','ok=opening&valid')
exec(code)''')
src=src.replace('     if j==90 and s==0:', '''     if j==90 and s==0 and start==0:
      for zt in f:
       ix=zt['day'];ii=loc[zt['id']]
       if not valid[ix,ii]:no_volume.append([version,rule,days[ix],cat[zt['id']],zt['quantity'],zt['price'],volume[ix,ii]])
     if j==90 and s==0:''')
no_volume=[]
run_source=src
for version,barfile,rules in [('origine','tmp12/barre.npz',['C','H']),('rettificata','tmp17/barre.npz',['C','H','Q','F','G','TIENI','CASSA','COMPRA']),('volume','tmp17/barre.npz',['C','H','G'])]:
 exec(run_source)
 pd.DataFrame(fills0,columns='base regola data isin quantita prezzo costo stop'.split()).to_csv(T16/('eseguiti_'+version+'.csv'),index=False)
 pd.DataFrame(wins,columns='base regola partenza dal al iniziale finale rendimento ordini costi'.split()).to_csv(R/('episodi_'+version+'.csv'),index=False)
 pd.DataFrame(rows).to_csv(T16/('conti_'+version+'.csv'),index=False)
df=pd.concat([pd.read_csv(T16/('conti_'+v+'.csv')) for v in ['origine','rettificata','volume']])
s=[]
for (chain,start,stress,rule),g in df.groupby(['catena','partenza','scenario','regola']):
 ref='TIENI' if rule in ['COMPRA','CASSA','TIENI'] else 'C'
 x=g.set_index('paniere');y=df[(df.catena==chain)&(df.partenza==start)&(df.scenario==stress)&(df.regola==ref)].set_index('paniere')
 d=(x.cagr-y.cagr).drop(0);assert len(d)==90
 s.append([chain,start,stress,rule,ref,x.cagr[0],x.dd[0],x.finale[0],x.ordini[0],x.volume_zero[0],x.cagr.drop(0).median(),d.median(),d.mean(),(d>1e-10).sum(),(d<-1e-10).sum(),(abs(d)<=1e-10).sum(),x.errore.max()])
v=pd.DataFrame(s,columns='catena partenza scenario regola riferimento cagr dd saldo ordini volume_zero mediana90 delta_mediana delta_medio meglio peggio pari errore'.split())
v.to_csv(R/'confronti.csv',index=False);print(v.query("partenza==0 and scenario=='base'").round(5).to_string(index=False))

pd.DataFrame(no_volume,columns='base regola data isin quote prezzo volume'.split()).to_csv(T16/'da_controllare.csv',index=False)
