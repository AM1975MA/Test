"""Frequenza congiunta delle coppie del piano più influente, a pesi obiettivo prima dei blocchi del broker."""
from misure import *
day=pd.read_csv(OUT/'piano_TR.csv').data.unique()
assert len(day)==1
wf=pd.read_csv(P/'pesi_TR.csv');w=wf[wf.data==day[0]].copy()
w['gruppo']=np.where(w.j==90,'catalogo','panieri')
for k in ['id1','id2']:w[k]=w[k].map(lambda x:f'T{x:04d}')
out=w.groupby(['gruppo','data','id1','id2','E14a','E14b','E0013a','E0013b']).size().reset_index(name='conti')
assert out.conti.sum()==91
save(out,OUT/'coppie_TR.csv')
