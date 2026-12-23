from pathlib import Path
import sys
tag=sys.argv[1]
s=Path('eq11/verifica.py').read_text().replace('tmp11/',f'tmp12/{tag}/').replace('tmp/prices','tmp12/prices').replace("src=Path('eq11');tmp=Path('tmp11')","src=Path('eq12')/tag;tmp=Path('tmp12')/tag")
s=s.replace("pd.read_csv(tmp/'copertura.csv').symbol.to_numpy()[cols]","pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')['names'][cols]].symbol.to_numpy()")
s=s.replace('from prova.rettifiche import carica','from fattori import arrays as carica').replace('sum(),11])','sum(),9])')
exec(s)
