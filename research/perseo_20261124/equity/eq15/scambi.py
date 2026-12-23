"""Diagnosi dopo gli esiti. Sostituzioni del piano nei soli tratti di dissenso."""
from pathlib import Path
src=Path('eq15/replica.py').read_text()
exec(src[:src.index('exec(code)')])
code=code.replace("if tag in ('A','C') else T","if tag in ('A','C') else T").replace(" B=Path('esecuzione')/tag if tag in ('A','C') else T"," B=Path('esecuzione/C')").replace("'tmp12/'+tag+'/dist_TR.npy'","'tmp12/C/dist_TR.npy'")
code=code.replace(" q['risk_mode']=", """ old=np.load('tmp201/piani_TR.npz');assert np.array_equal(old['ix'],P['ix'])
 h=old['ids'][90,4];c=P['ids'][90,4]
 d=(np.sort(h,axis=1)!=np.sort(c,axis=1)).any(1)
 di=np.flatnonzero(d&~np.r_[False,d[:-1]])
 assert pd.DatetimeIndex(q['dates'][di]).strftime('%Y-%m-%d').tolist()==['2025-09-03','2026-07-02']
 if tag=='SET':d[di[1]:]=False
 if tag=='LUG':d[:di[1]]=False
 if tag=='NOMI':
  for l,k in enumerate([0,4]):
   ids=P['ids'][90,k];new=old['ids'][90,k];before=ids.copy()
   for i in np.flatnonzero(d):
    missing=np.setdiff1d(new[i],ids[i]);slot=np.flatnonzero(~np.isin(ids[i],new[i]))
    assert len(missing)==len(slot)==1
    if P['alert'][90,l,i]==ids[i,slot[0]]+1:P['alert'][90,l,i]=missing[0]+1
    ids[i,slot[0]]=missing[0]
 else:
  for k in ['ids','w','mode','alert']:P[k][90][:,d]=old[k][90][:,d]
 q['risk_mode']=""")
exec(code)
rows=[]
for tag in ['SET','LUG','DUE','NOMI']:
 _,w,_=run(tag);rows.extend(w)
pd.DataFrame(rows,columns='ramo conto modello partenza periodo dal al rendimento cagr dd ordini iniziale finale'.split()).to_csv(R/'scambi.csv',index=False)
