"""Verifica di consistenza e sintesi degli esperimenti sugli spareggi."""
import pandas as pd
import sys
from pathlib import Path
out=[]
for mode,root in zip(['R_RA_L_LA','solo_R'],sys.argv[1:3],strict=True):
    path=Path(root)
    base=pd.read_csv(path/'spareggi.csv')
    ties=pd.read_csv(path/'massimi.csv')
    effects=pd.read_csv(path/'effetti.csv')
    accounts=pd.read_csv(path/'conto.csv')
    assert len(base)==93 and base.testati.sum()==46143
    assert len(ties)==base.massimi_pari.sum()
    assert len(effects)==base[['PRIMO','SECONDO','DUE']].sum().sum()
    assert not ties.duplicated(['area','gruppo','data','ruolo','voto']).any()
    assert not effects.duplicated(['area','gruppo','data','ramo','voto']).any()
    assert not accounts.duplicated(['area','gruppo','ramo','gestione']).any()
    assert ties.R_saltato.sum()==35 and (ties.R_saltato*ties.nome_diverso).sum()==32
    assert set(effects.area)=={'USA'}
    assert not accounts[accounts.gruppo=='FULL'].ordini_cambiati.any()
    r=lambda x:set(x[['area','gruppo','ramo']].itertuples(index=False,name=None))
    for k in ['F','R']:
        t=accounts[accounts.gestione==k]
        assert r(t)==r(effects)
        out.append(dict(parita=mode,gestione=k,metodi_cambiati=ties.metodo_diverso.sum(),
           nomi_cambiati=ties.nome_diverso.sum(),coppie_cambiate=len(effects),
           universi=effects.gruppo.nunique(),revisioni=base.revisioni_toccate.sum(),
           rami=len(t),ordini_controllati=t.ordini_orig.sum(),rami_ordini_diversi=t.ordini_cambiati.sum(),
           rami_saldi_diversi=(t.sedute_saldo_diverso>0).sum(),rami_regole_diverse=(t.mesi_regola_diversa>0).sum(),
           cali=(t.delta_pp<0).sum(),aumenti=(t.delta_pp>0).sum(),minimo_pp=t.delta_pp.min(),massimo_pp=t.delta_pp.max()))
data=pd.DataFrame(out)
data.to_csv(Path(sys.argv[1])/'confronto.csv',index=False)
print(data.to_string(index=False))
