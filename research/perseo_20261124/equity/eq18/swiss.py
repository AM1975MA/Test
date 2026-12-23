from piazze import *
pool=['CBGOLD.SW','DFND.SW','MDX.SW','MD4X.VI','5J50.F','UBUD.F','EMNE.L']
for s in pool:sources[s+'.json']=sources['EMNE.L.json'].replace('EMNE.L',s)
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,[s+'.json' for s in pool]))
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(scarica,['CBGOLD_SWX_USD','CBGOLD_SIX_USD','DFND_SWX_EUR','DFND_SWX_USD','MDX_SWX_EUR','MD4X_VIE_EUR']))
