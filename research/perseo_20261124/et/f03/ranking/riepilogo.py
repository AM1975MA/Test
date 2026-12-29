"""Sintesi dei file prodotti da alberi.py, spareggi.py ed effetto_voto.py."""
from pathlib import Path
import pandas as pd
import sys
p=Path(sys.argv[1])
a=pd.concat([pd.read_csv(p/f'fit_{m}.csv') for m in ['TR','USA','EU']],ignore_index=True)
assert len(a)==2*6386 and not a[['area','gruppo','data','modello']].duplicated().any()
a['catalogo']=a.gruppo.eq('FULL')
assert a.groupby(['area','modello']).gruppo.nunique().eq(31).all()
def table(axes):
    return a.groupby(axes,as_index=False).agg(
        stime=('data','size'),da=('data','min'),a=('data','max'),
        minimo_distacco=('distacco','min'),punteggi=('punteggi','sum'),scarto_score=('err_score','max'),
        non_identici=('non_identici','sum'),oltre_1e10_neg=('oltre_tol','sum'),
        coppie_diverse=('coppie_diverse','sum'),posti_diversi=('posti_diversi','sum'),
        scarto_loss=('err_loss','max'),loss_1_media=('loss1','mean'),loss_24_media=('loss24','mean'),
        loss_calata=('calo','sum'))
table(['area','gruppo','modello']).to_csv(p/'alberi.csv',index=False)
t=table(['area','catalogo','modello'])
t.to_csv(p/'aree.csv',index=False)
print(t.to_string(index=False))
print(a[['punteggi','non_identici','oltre_tol','coppie_diverse','posti_diversi','calo']].sum())
print(a[['err_score','err_loss']].max())
s=pd.read_csv(p/'spareggi.csv')
print(s.drop(columns=['gruppo']).groupby('area').sum().T)
print(s[s.gruppo=='FULL'].T)
ct=pd.read_csv(p/'conto.csv')
print(ct.groupby(['area','gestione']).agg(casi=('ramo','size'),ordini_orig=('ordini_orig','sum'),cambiati=('ordini_cambiati','sum'),variazione_min=('delta_pp','min'),massima=('delta_pp','max')))
print(ct[ct.gruppo=='FULL'].to_string(index=False))
