"""Paired errors by calendar origin, block uncertainty and exact prefix checks."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from dati import ROOT

def paired(frame,key,model,reference):
    wide=frame.pivot(index='origine',columns='metodo',values=key)[[model,reference]]
    assert wide.notna().all().all()
    x,b=wide.to_numpy().T;n=len(b);rng=np.random.default_rng(9801)
    start=rng.integers(0,n,(5000,(n+12)//13,1))
    take=((start+np.arange(13))%n).reshape(5000,-1)[:,:n]
    gain=1-x.mean()/b.mean()
    draws=1-x[take].mean(1)/b[take].mean(1)
    return gain,*np.quantile(draws,[.025,.975])

def read(root,m,file):return pd.read_csv(root/m/file)
def audit_prefix(m,big,short,files):
    checks=[]
    for f in files:
        a=read(big,m,f);b=read(short,m,f)
        if 'fine' in a.columns:a=a[a.fine<='2025-06-30']
        else:a=a[a.origine<=b.origine.max()]
        pd.testing.assert_frame_equal(a.reset_index(drop=True),b.reset_index(drop=True),check_exact=True)
        checks.append((m,f,len(b)))
    return checks

def evaluate(full,prefix,amp,shortamp,out):
    choice=json.loads((out/'scelte.json').read_text())
    base,speed=choice['base'],choice['velocita']
    width=json.loads((out/'scelta_ampiezza.json').read_text())['ampiezza']
    stats=[];intervals=[];horizons=[];regimes=[];checks=[];ticker=[];widths=[];sensitivity=[]
    for m in ['EU','USA','TR']:
        d=read(full,m,'origini.csv.gz');a=read(amp,m,'ampiezza_origini.csv.gz')
        for df,label,k,pairs in [(d,'centro','errore',[(base,'piatta'),(speed,base),(speed,'piatta')]),
                                 (d,'forma','errore_forma',[(base,'piatta'),(speed,base)]),
                                 (a,'ampiezza','pinball',[(width,'storica')]),
                                 (a,'ampiezza_grezza','pinball_grezza',[(width,'storica')])]:
            for model,ref in pairs:
                if model==ref:continue
                intervals.append((m,label,model,ref,*paired(df,k,model,ref)))
        for model,g in d.groupby('metodo'):
            stats.append((m,model,len(g),g.famiglie.sum(),g.con_storia.sum(),g.errore.mean(),g.errore_rendimento.mean(),g.errore_forma.mean(),
                          g.direzione5.mean(),g.direzione10.mean(),g.direzione21.mean(),g.origine.min(),g.origine.max(),g.fine.max()))
        for model,g in a.groupby('metodo'):
            widths.append((m,model,len(g),g.famiglie.sum(),g.pinball.mean(),g.pinball_grezza.mean(),g.copertura.mean(),g.semiampiezza21.mean()))
        h=read(full,m,'orizzonti_date.csv.gz')
        hor=h.groupby(['metodo','h'])[['errore','errore_rendimento','direzione','sempre_su','copertura_segno','sens_su','sens_giu']].mean().reset_index()
        hor['bilanciata']=(hor.sens_su+hor.sens_giu)/2
        horizons.append(hor.assign(mercato=m))
        f=read(full,m,'forme.csv.gz')
        for (model,kind),g in f.groupby(['metodo','percorso']):
            regimes.append((m,model,kind,g.casi.sum(),g.segni_corretti.sum(),g.segni_corretti.sum()/g.casi.sum(),g.errore.mean()))
        t=read(full,m,'ticker.csv.gz')
        for rule,ref in [(base,'piatta'),(speed,base)]:
            wide=t.pivot(index='ticker',columns='metodo',values='errore')
            counts=t[t.metodo==rule].set_index('ticker').origini
            known=wide.loc[counts[counts>=24].index]
            ticker.append((m,rule,ref,len(known),(known[rule]<known[ref]).mean(),
                           (1-known[rule]/known[ref]).median()))
        # Stratify by calendar year; primary scoring always keeps the complete confirmation period.
        for year,g in d.groupby(d.origine.str[:4]):
            s=g.groupby('metodo').errore.mean()
            sensitivity.append((m,year,1-s[base]/s.piatta,1-s[speed]/s[base]))
        checks.extend(audit_prefix(m,full,prefix,['impronte.csv','origini.csv.gz','orizzonti_date.csv.gz','forme.csv.gz']))
        checks.extend(audit_prefix(m,amp,shortamp,['ampiezza_impronte.csv','ampiezza_origini.csv.gz']))
    for name,rows,cols in [
        ('conferma_centro',stats,'mercato metodo date esempi con_storia errore errore_rendimento errore_forma direzione5 direzione10 direzione21 prima_origine ultima_origine ultimo_esito'),
        ('confronti_appaiati',intervals,'mercato misura modello controllo riduzione limite_inf limite_sup'),
        ('conferma_ampiezza',widths,'mercato modello date esempi pinball pinball_grezza copertura estremo_superiore21'),
        ('forme_realizzate',regimes,'mercato metodo percorso casi segni_corretti frequenza_segni_corretti errore'),
        ('dispersione_ticker',ticker,'mercato modello controllo ticker_con_24_origini quota_migliorati riduzione_mediana'),
        ('sensibilita_anno',sensitivity,'mercato anno guadagno_storico_su_piatta guadagno_velocita_su_storico'),
        ('verifica_prefisso',checks,'mercato file righe_identiche')]:
        pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
    pd.concat(horizons).to_csv(out/'orizzonti.csv',index=False,float_format='%.10g')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('full','prefix','amp','shortamp','out'):a.add_argument(arg,type=Path)
    p=a.parse_args();evaluate(p.full,p.prefix,p.amp,p.shortamp,p.out)
