"""Regola di veto della seconda gamba, applicata al portafoglio nativo."""
from pathlib import Path
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
OUT=HERE/'risultati'

class Veto:
    def __init__(self, base, names, dates, candidates, signals):
        self.base=base
        self.executed_tape=base.copy()
        self.names={str(v):i for i,v in enumerate(names)}
        self.dates=dates
        self.candidates=candidates
        self.signals=signals.set_index('date')
        self.active=None
        self.previous=None
        self.log=[]
    def before(self,k,target,held):
        day=self.dates[k]
        goal=self.base[k].copy()
        if day in self.signals.index:
            row=self.signals.loc[day]
            prev=self.previous
            self.active=None
            chosen=row.b
            status='flusso_sotto_soglia' if row.covered else 'copertura_insufficiente'
            if row.high:
                status='precedente_assente'
                if pd.notna(prev) and pd.notna(row.a) and pd.notna(row.b):
                    c=self.candidates.loc[day]
                    i,j,h=[self.names[t] for t in (row.a,row.b,prev)]
                    if prev==row.b:
                        status='stessa_seconda'
                    elif prev==row.a or c.at[prev,'family'] in [c.at[row.a,'family'],c.at[row.b,'family']]:
                        status='stessa_esposizione'
                    elif c.at[prev,'reason']=='non_idoneo_o_senza_rango' or pd.isna(c.at[prev,'rank']) or min(c.at[prev,'cluster'],c.at[row.a,'cluster'])<0 or c.at[prev,'cluster']==c.at[row.a,'cluster']:
                        status='idoneita_o_cluster'
                    elif min(goal[i],goal[j])<=1.e-12 or goal[h]>1.e-12:
                        status='coppia_o_pesi'
                    elif held['units'][h]<=1.e-12 or held['lock_until'][h]>=k:
                        status='precedente_non_detenuta_o_in_stop'
                    elif held['units'][j]>1.e-12:
                        status='proposta_gia_detenuta'
                    else:
                        chosen=prev
                        self.active=(j,h)
                        status='veto'
            self.previous=chosen if pd.notna(row.a) and pd.notna(chosen) else None
            self.log.append(dict(date=day,a=row.a,b=row.b,previous=prev,selected=chosen,status=status))
        if self.active:
            donor,keep=self.active
            goal[keep]+=goal[donor]
            goal[donor]=0
        self.executed_tape[k]=goal
        return goal
