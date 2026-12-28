"""Riscontri sui verbali e sintesi. Non calcola rendimenti."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
assert __debug__
out=Path('W21N')
p=out/'privato'
def load(n):
    return pd.read_csv(p/(n+'.csv'))
v=load('universi')
w=load('finestre')
a=load('repliche')
s=load('trimestri')
b=load('barriere')
f=load('stima_stop')
gr=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
ar=['TR','USA','EU']
mods=['D','XD101','R010']
sc=['base','ritardo','severo']
months=pd.period_range('2024-01','2026-10',freq='M')
def check(t,keys,values):
    ix=pd.MultiIndex.from_product(values)
    got=pd.MultiIndex.from_frame(t[keys.split()])
    assert got.is_unique and len(ix)==len(got) and len(ix.difference(got))==0
check(v,'gruppo area',[gr,ar])
check(a,'gruppo area modello scenario',[gr,ar,mods,sc])
check(w.assign(m=w.inizio.str[:7]),'gruppo area m',[gr,ar,months.astype(str)])
check(s,'gruppo trimestre',[gr,months[::3].astype(str)])
check(b,'gruppo area modello',[gr,ar,mods[:2]])
check(f,'gruppo mese',[gr,months.astype(str)])
period=lambda x: pd.to_datetime(x).dt.to_period('M').astype('int64')
assert (period(w.inizio)==period(w.taglio)+1).all()
assert (period(w.inizio_vol)==period(w.taglio)-12).all()
assert (period(w.saldo)==period(w.inizio)+1).all()
assert ((w.ridge>w.inizio)&(w.ridge<w.saldo)&(w.target_maturato<w.ridge)).all()
assert w.distacco.min()>=18 and w.embargo.min()>=5 and w.gruppi_fit.min()>=12
assert w.fattore_XD101.between(0,1,inclusive='right').all()
assert (s.ultima_maturazione<s.trimestre).all() and s.mesi_min.min()>=12 and s.errore_S11.max()<1e-10
assert v.embargo_min.min()>=5 and v.gruppi_min.min()>=12 and a.errore_saldo.max()<1e-6
assert (f.ultimo_target<f.mese+'-01').all() and (f.ultima_ammissione<f.mese+'-01').all()
assert (f.n_comune==f.n_locale+f.esclusi).all()
assert (f.loc[f.gruppo=='FULL','esclusi']==0).all()
for j in range(1,16):
    x=f[f.gruppo.str.startswith(f'{j:02}')].groupby('mese')
    assert (x.n_comune.nunique()==1).all() and (x.n_locale.sum()==x.n_comune.first()).all()
for x in [a,w,b,v]:
    x['ambito']=np.where(x.gruppo=='FULL','catalogo','panieri')
aa=a[(a.scenario=='base')&(a.modello!='R010')]
merged=b.merge(aa,on=['area','gruppo','modello','ambito'],validate='one_to_one')
assert (merged.stop_base==merged.stop).all()
assert (b.loc[b.gruppo=='FULL',['distanze_diverse','stop_solo_comune','stop_solo_locale']]==0).all().all()
b['divergenze']=b.stop_solo_comune+b.stop_solo_locale
b['almeno_una']=b.divergenze>0
b['distanza_cambiata']=b.distanze_diverse>0
b['n']=1
def agg(x):
    return x.groupby(['ambito','area','modello'],as_index=False).sum(numeric_only=True)
agg(b).to_csv(out/'stop.csv',index=False)
keys=['ambito','area']
r=v.groupby(keys).agg(universi=('gruppo','count'),titoli_min=('titoli','min'),titoli_max=('titoli','max'),fit_ridge=('fit_ridge','sum'),embargo_min=('embargo_min','min'),gruppi_min=('gruppi_min','min'))
r=r.join(w.groupby(keys).agg(finestre=('gruppo','count'),distacco_min=('distacco','min'),embargo_test_min=('embargo','min'),gruppi_test_min=('gruppi_fit','min')))
r=r.join(a.groupby(keys).agg(repliche=('gruppo','count'),ordini=('ordini','sum'),errore_max=('errore_saldo','max')))
r.to_csv(out/'controlli.csv',float_format='%.10g')
z=f[f.gruppo!='FULL']
fraction=z.esclusi/z.n_comune
assert abs(fraction.mean()-.5)<1.e-12
msg=f"""Collaudo storico gennaio 2024–ottobre 2026. Finestre prospettiche valutate 0.
Maschere 15 coppie A/B per area, complementari e disgiunte per gruppo17.
Universi {len(v)}, finestre {len(w)}, di cui {sum(w.gruppo!='FULL')} sulle 90 metà e {sum(w.gruppo=='FULL')} sui tre cataloghi.
Ridge per prefisso {v.fit_ridge.sum()} aggiornamenti inclusa formazione. Embargo minimo {v.embargo_min.min()} sedute, nei mesi esterni {w.embargo.min()}. Gruppi minimi {v.gruppi_min.min()}, nei mesi esterni {w.gruppi_fit.min()}.
S11 {len(s)} verifiche gruppo-trimestre, {s.previsioni.sum()} previsioni, errore massimo {s.errore_S11.max():.4g}. Stima congiunta tra aree.
Taglio volatilità {w.distacco.min()}–{w.distacco.max()} sedute prima del mese. Prefissi interni {2*len(w)}, prefissi esterni base {3*len(w)}, compreso il saldo finale.
Traiettorie {len(a)}, ordini simulati {a.ordini.sum()}, zero divergenze dagli archivi W21. Errore massimo di riconciliazione {a.errore_saldo.max():.4g}.
Stop pre, stime mensili locali {len(z)}, mesi di controllo {len(months)}. Righe del gruppo complementare {fraction.min():.2%}–{fraction.max():.2%} del campione condiviso.
Controllo condizionato ai segnali esistenti. Le date registrate non provano il momento di pubblicazione.
"""
(out/'verifica.txt').write_text(msg)
print(msg)
