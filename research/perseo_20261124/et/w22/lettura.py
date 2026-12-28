"""Dettagli descrittivi degli episodi emersi. Non seleziona parametri."""
import pandas as pd
from pathlib import Path
w=Path('W22')
x=pd.read_csv(w/'privato/scelte.csv')
a=x.query('area=="TR" and gruppo!="FULL" and stato=="D" and layer in ["L12","L13"]')
for lab,b in a[a.scelta>0].groupby("layer"):
 print(lab,'quota del vantaggio interno medio dovuta al calo',round(b.rischio.mean()/b.vantaggio.mean(),5))
 print('Scelta sotto o alla soglia 0,02 per la sola crescita',sum((b.remoto+b.recente)<=.02),'su',len(b))
 print('Mesi confermati con recente non positivo',sum((b.precedente==b.scelta)&(b.recente<=0)))
for lab,date in [('L12','2025-11-03'),('L13','2024-11-01')]:
 v=a[(a.layer==lab)&(a.mese==date)]
 print(lab,date,'per opzione')
 print(v.groupby('scelta').delta_pb.agg(['size','mean']).round(4).to_string())
 print('Conferme',sum(v.scelta==v.precedente),'su',len(v))
 print('Quota sul saldo delle differenze in pb',round(v.delta_pb.sum()/a[a.layer==lab].delta_pb.sum(),5))
print('Le quote non sono contributi additivi al CAGR.')
