"""Simula i 13 percorsi dentro ciascun gruppo e verifica ogni tratto esterno."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
root=Path.cwd()
KEY=sys.argv[1];P=root/'W17/privato';V=P/KEY
cat=pd.read_csv(P/'universo.csv',keep_default_na=False)
code=(root/'W16/confronto.py').read_text()
init=code[:code.index('z=model.market(m);')]
init=init.replace("V=Path('W16').resolve();","")
init=init.replace('exec(s)\nexec(s.replace',"""exec(s.replace('np.load(B/','np.load(V/').replace('_fit.npz','_ridge.npz'))
exec(s.replace""")
exec(init)
sel=(W/'prova.py').read_text()
exec(sel[sel.index('def draw'):sel.index('def area')])
def supply(m,typ):
 with np.load(V/f'W_{m}_{typ}.npz') as f:return f['plan'],f['mode']
model.choices=supply
base=model.train(('NO_CLUSTER',0))
if KEY=='FULL':np.testing.assert_allclose(base,np.load(B/'s11.npy'),atol=1.e-10,rtol=0,equal_nan=True)
np.save(V/'s11.npy',base)
body=code[code.index('z=model.market(m);'):code.index("print(m,'13 strategie")]
body=body.replace("base=np.load(B/'s11.npy')","")
body=body.replace("if orig or field in ['cap','brake','shock']:","if KEY=='FULL' and (orig or field in ['cap','brake','shock']):")
data=[];logs=[];audit=[]
for m in ['TR','USA','EU']:
 exec(body)
 tab=cat.loc[cat.market==m].reset_index(drop=True)
 keep=tab[KEY].to_numpy(bool) if KEY!='FULL' else np.ones(len(tab),bool)
 np.testing.assert_array_equal(tab.ticker,q['tickers'][:-2])
 oref=np.load(root/'W16'/f'{m}_ris.npz')
 idx0=mo[27];cuts=mo[47:81];c=cuts-idx0
 assert all(cuts<mo[48:82]-5)
 def sim(g,i,j):
    ids,w,mode,br,cap,shock=g
    assert np.all(np.r_[keep,True,True][ids[i:j]])
    dist=q['dist'] if br.all() else .055 if not br.any() else np.where(br[:,None],q['dist'],.055)
    return conto.simula(m,ids,w,mode,dist,cap,i,j,shock=shock,intere=1,slip=10)[:2]
 lib=original[0];values=[];risks=[];out={}
 for key in keys:
    v,o=sim(lib[key],idx0,cuts[-1])
    assert keep[o['id']].all()
    # Valori ai tagli calcolati in un passaggio. Replica tronca al primo e al taglio mediano.
    for cut in cuts[[0,17]]:
        v2,o2=sim(lib[key],idx0,cut)
        np.testing.assert_array_equal(v2,v[:len(v2)])
        np.testing.assert_array_equal(o2,o[o['day']<cut])
    values.append(v[c]);risks.append(np.maximum.accumulate(1-v/np.maximum.accumulate(v))[c])
    out['interno_'+key]=v;out['ordini_'+key]=o
 values=np.array(values);risks=np.array(risks)
 out.update(valori=values,rischio=risks,tagli=cuts,strategie=np.array(keys))
 plans={'graduale':[],'libero':[]}
 for k,cut in enumerate(cuts):
    for tag,i,cost,score in select(values[:,k],risks[:,k],(d[cut]-d[idx0]).days/365.2425):
        if tag in plans:
            plans[tag].append(i)
            logs.append([KEY,m,tag,d[mo[k+48]].date(),d[cut].date(),keys[i],values[i,k],risks[i,k],score])
 if KEY=='FULL':
    f=pd.read_csv(W/'scelte.csv').query('area==@m')
    for t,p in plans.items():assert list(f.loc[f.modello=='Esteso_'+t,'scelta'])==[keys[k] for k in p]
 for tag,name in [('G','graduale'),('L','libero'),('M','graduale')]:
    lib=(control if tag=='M' else original)[0]
    idx=np.array(plans[name])[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
    g=[np.stack([lib[key][j] for key in keys])[idx,np.arange(n)] for j in range(6)]
    for field,v in zip(fields,g):out[tag+'_'+field]=v
    nav,o=sim(g,start,end)
    if KEY=='FULL':
        np.testing.assert_array_equal(nav,oref[tag])
        np.testing.assert_array_equal(o,oref[tag+'_ord'])
    assert keep[o['id']].all()
    err,cash=check(m,start,end,nav,o,np.where(g[3][:,None],q['dist'],.055),1,0,15,10,0,m=='TR')
    for cut in mo[[49,65,81]]:
        v2,o2=sim(g,start,cut)
        np.testing.assert_array_equal(v2,nav[:len(v2)])
        np.testing.assert_array_equal(o2,o[o['day']<cut])
    audit.append([KEY,m,tag,len(o),err,cash,len(np.unique(o['id'])),(np.diff(plans[name])!=0).sum(),sum(keys[k].startswith('H_') for k in plans[name])])
    out[tag]=nav;out[tag+'_ord']=o
    for month,ln in zip(d[mo[48:82]],np.diff(np.log(nav[mo[48:]-start]))):
        data.append([KEY,m,tag,month.strftime('%Y-%m'),ln])
 np.savez_compressed(V/f'{m}_conti.npz',**out)
 print(KEY,m,'OK',flush=True)
for path,rows,cols in [('mesi',data,'gruppo area modello mese logret'),('scelte',logs,'gruppo area selettore mese fino strategia saldo DD punteggio'),('audit',audit,'gruppo area modello ordini erroreNAV cassaMin distinti cambi mesi_H')]:
 pd.DataFrame(rows,columns=cols.split()).to_csv(V/(path+'.csv'),index=False)
