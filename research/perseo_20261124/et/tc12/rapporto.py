from pathlib import Path
import pandas as pd,numpy as np,sys,json
T=Path(__file__).parent;R=T/'out'
def rd(k):return pd.read_csv(R/(k+'.csv'))
def clean(x):
    if pd.isna(x):return None
    if isinstance(x,str):return x
    return round(float(x),6)
out={}
def add(tab,mon,kind):
    c=rd(tab);m=rd(mon)
    if kind=='e':
        c=c[c.rientro.isin(['F8M','F8','R8','F8S','R8M','R8S'])]
    keys=['area','scenario']+(['metodo'] if kind=='p' else ['ingresso','rientro'])
    rows=m.groupby(keys);cols=['saldo','ord_pct','forti_pct','persi','min_pp','dd_pct','stallo','cinque_forti_pct','proprio_n_forti','proprio_forti_pct','proprio_persi','cambi']
    for i,r in c.iterrows():
        if kind!='p' and r.ingresso in ['Z','I150']:continue
        ix=tuple(r[k] for k in keys);ms=rows.get_group(ix)
        name=r.metodo if kind=='p' else r.ingresso+'/'+r.rientro
        tag=out.setdefault(r.area,{}).setdefault(r.scenario,{})
        assert name not in tag and len(ms)==22
        tag[name]=dict(zip(cols,(clean(r[k]) for k in cols)))
        tag[name]['m']=[[clean(s.get(k)) for k in ['mese','r_pct','vsZ_pp','saldo','forte','oltre5','durata','segnale','apertura','azione','contiguo' if kind=='p' else 'nuova_scelta']] for _,s in ms.iterrows()]
add('modelli','mesi_modelli','p')
add('conti','mesi','r')
add('estensione/conti','estensione/mesi','e')
s=(T/'pagina.html').read_text().replace('__DATA__',json.dumps(out,separators=(',',':'),allow_nan=False))
Path(sys.argv[1]).write_text(s)
print(sum(len(z) for y in out.values() for z in y.values()))
