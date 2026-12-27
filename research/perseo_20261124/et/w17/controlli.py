"""Verifiche aggiuntive, ricostruzione delle scelte e diagnosi condizionale."""
from pathlib import Path
import numpy as np,pandas as pd,glob,hashlib
B=Path('W17');P=B/'privato'
div=pd.read_csv(B/'divisioni.csv')
t=pd.read_csv(P/'universo.csv',keep_default_na=False)
df=pd.read_csv(B/'conti.csv')
names=pd.read_csv(P/'verifica_extra.csv')
assert not (set(names['isin'])&set(t['isin']) or set(names.symbol)&(set(t.symbol)|set(t.ticker)))
assert len(names)==282
k=div.gruppo.unique()
a=pd.concat([pd.read_csv(P/u/'attribuzione.csv',float_precision='round_trip') for u in k])
assert len(a)==270 and a.erroreNAV.max()<1.e-6
s=a.merge(df,on=['gruppo','area','modello'],validate='1:1')
np.testing.assert_allclose(s.meta_scelte_proprie,s.CAGR,atol=1.e-7,rtol=0)
a.to_csv(B/'attribuzione.csv',index=False,float_format='%.10g')
indices=['area','modello']
a['selettore_meglio']=(a.effetto_selettore>1.e-8).astype(int)
med=a.groupby(indices)[['pieno','meta_scelte_pieno','meta_scelte_proprie','effetto_universo','effetto_selettore','mesi_diversi']].median()
med['selettore_meglio']=a.groupby(indices).selettore_meglio.sum()
med.to_csv(B/'diagnosi.csv',float_format='%.10g')
print(med.round(2).to_string())
tr=t.query("market=='TR'")
recent=set(tr[tr.listing>='2024-01-01'].ticker)
F=Path('D2/inputs/Perseo_F29/frozen/project/u76/results/TR')
u=pd.concat([pd.read_csv(x) for x in sorted(F.glob('CANDIDATI_*.csv.gz'))])
u=u[(u.date>='2024-01-01')&(u.date<'2026-11-01')]
assert (u.score_date<u.date).all() and (u.known<u.date).all()
samp=[len(recent&set(g.ticker)) for g in [u,u[u.eligible],u[u['rank']<=10],u[u['rank']<=2]]]
print('TR nuovi Xetra presenti U76, eleggibili almeno una volta, entro i primi dieci, entro i primi due',samp)
assert samp[0]==samp[1]==233
n=0;ordn=0;tests=0;rows=[]
for m in ['TR','USA','EU']:
 t0=t[t.market==m].reset_index(drop=True)
 mo=np.load('W16/'+m+'_ris.npz')['mo']
 days=pd.DatetimeIndex(np.load('W16/'+m+'_ris.npz')['dates'])
 start=mo[60]-mo[48];y=(days[mo[82]]-days[mo[60]]).days/365.2425
 assert str(days[mo[60]])[:7]=='2025-01'
 for g in ['FULL',*k]:
    b=P/g
    if g!='FULL':
        names=t0.loc[t0[g],'ticker']
        assert hashlib.sha256(('\n'.join(sorted(names))+'\n').encode()).hexdigest()==div[(div.gruppo==g)&(div.area==m)].impronta.item()
    z=np.load(b/f'{m}_conti.npz');sc=pd.read_csv(b/'scelte.csv').query('area==@m')
    for tag,l in [('graduale',1.),('libero',0.)]:
        mat=z['valori']*np.minimum(1.,(1-z['rischio'])/(1-z['rischio'][0]))**l
        chosen=np.argmax(mat>=mat.max(0)[None,:]*np.exp(-1.e-12),axis=0)
        q=sc[sc.selettore==tag]
        assert list(q.strategia)==list(z['strategie'][chosen])
        assert list(q.fino)==list(days[z['tagli']].strftime('%Y-%m-%d'))
        assert list(q.mese)==list(days[mo[48:82]].strftime('%Y-%m-%d'))
        n+=len(chosen)
    for tag in ['G','L','M']:
        o=z[tag+'_ord']
        if g=='FULL':
            w=np.load('W16/'+m+'_ris.npz')
            np.testing.assert_array_equal(w[tag],z[tag]);np.testing.assert_array_equal(w[tag+'_ord'],o)
        else:
            assert t0[g].to_numpy()[o['id']].all()
            assert np.r_[t0[g].values,True,True][z[tag+'_ids'][mo[48]:mo[82]]].all()
            ordn+=len(o)
        tests+=1
    v=[100*((z[x][-1]/z[x][start])**(1/y)-1) for x in ['G','L','M']]
    rows.append([m,g,*v,v[0]-v[2],v[1]-v[2]])
sr=pd.DataFrame(rows,columns='area gruppo G L M G_M L_M'.split())
sr.to_csv(B/'dal_2025.csv',index=False,float_format='%.10g')
print('2025 fino a ottobre 2026, mesi consecutivi. Annualizzazione per giorni effettivi')
print(sr[sr.gruppo!='FULL'].groupby('area')[['G','L','M','G_M','L_M']].median().round(3))
print(sr[sr.gruppo=='FULL'].round(3))
print('Verifica esatta del selettore',n,'decisioni. Conti',tests,'di cui 9 repliche. Ordini nelle due metà',ordn)
assert n==6324 and tests==279 and ordn==43403
