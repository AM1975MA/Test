"""Verifica esplorativa successiva. Eliminazione dei due eventi anche dalla calibrazione ed esame di stabilità."""
import numpy as np,pandas as pd,sys
from pathlib import Path
sys.path.insert(0,'eq12')
import scelta as sc
sc.plans,sc.ranks=sc.parentsC()
T=Path('tmp16');R=Path('eq16');r=np.load('tmp12/panieri_id.npy')
D=['2025-09-03','2026-07-02']
for b in 'HC':
 a=pd.read_csv(T/f'proposte_{b}.csv',parse_dates=['date','end']);a.month=a.date.dt.to_period('M')
 # Scarto di una proposta matura, in tutte le aree, anche se non eseguita.
 keep=[]
 for j,g in a.groupby('replica'):
  for x in g[(g.market=='TR')&g.passed].itertuples():
   h=g[(g.end<x.month.start_time)&g.net.notna()];l=h[h.market=='TR'];local=(h.market=='TR').astype(int)
   gain=x.pred+.5*((h.bias.sum()-h.bias)/(len(h)-1)+(l.bias.sum()-local*h.bias)/(len(l)-local))
   prob=.5*((1+h.win.sum()-h.win)/(len(h)+1)+(1+l.win.sum()-local*h.win)/(len(l)+2-local))
   ok=(gain>0)&(prob>.5)&(len(l)-local>=8)&(h.month.nunique()-h.groupby('month').win.transform('size').eq(1).astype(int)>=12)
   if ok.all():keep.append([j,x.event])
 p=np.load(T/b/'plans_TR_D.npz')['plan'];ix=np.load(T/b/'plans_TR_D.npz')['ix']
 stable=np.zeros(p.shape[:2],bool);stable[tuple(np.array(keep).T)]=True
 p[:,:,6]*=stable
 (T/(b+'S')).mkdir(exist_ok=True)
 np.savez(T/(b+'S')/'plans_TR_D.npz',plan=p)
 # I nomi rimangono i titolari U109 nei due eventi TR. Le proposte non lasciano etichette in memoria.
 sc.proposte=sc.calibrate(a[~((a.market=='TR')&a.date.isin(pd.to_datetime(D)))].iloc[:,:12].copy())
 sc.ss={'TR':sc.selezione('TR')};sc.B=T/(b+'E');sc.B.mkdir(exist_ok=True)
 print(b,sc.completa('TR'))
# Usiamo lo stesso motore e gli stessi conti, con sostituzione per posizione.
src=Path('eq16/conti.py').read_text()
src=src.replace("for k in 'HC'","for k in ['H','C','HS','CS','HE','CE']")
src=src.replace("['H','C','NO','DOPPIO','H0','C0','NO0','DOPPIO0']","['H','C','HS','CS','HE','CE']")
src=src.replace("touched=np.flatnonzero(np.any((plans[tag][:,:,6]+plans[other][:,:,6])>0,axis=0))","touched=range(106)")
src=src.replace('plans[other][:,e,6]','plans[rule][:,e,6]')
src=src[:src.index('    after=orig')]+'''    after=at(rule,j,e)
'''+src[src.index('    if set(before)'):]
src=src[:src.index('pd.DataFrame(fills0')]+src[src.index('df=pd.DataFrame(rows)'):]
src=src.replace("'conti.csv'","'conti_extra.csv'").replace("'confronti.csv'","'extra.csv'")
exec(src)
