from pathlib import Path
s=Path('tc.py').read_text().replace('serie.json','aggiunte.json').replace('y=z[name];req=',"i+=8;y=np.load(p/(name+'.npy'));req=").replace("out/tradingcalc.csv","out/tradingcalc_pari.csv")
exec(s)
