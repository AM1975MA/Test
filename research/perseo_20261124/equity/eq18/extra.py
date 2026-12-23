from piazze import *
pool=['ARMY.L','DFND.MI','DFND.AS','DFND.PA','DFND.L','NATO.L','GOLD.L','GDX.L','MDAX.PA','MDA.PA','LYXMDA.DE','MDX.F','MD4X.BR','MDX.DE','MDX.AS']
for s in pool:sources[s+'.json']=sources['EMNE.L.json'].replace('EMNE.L',s)
sources['UBUD.DE.just.json']=sources['EMNE.DE.json'].replace('IE00BHZPHZ28','IE00B7KMNP07')
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,[s+'.json' for s in pool]+['UBUD.DE.just.json']))
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(scarica,['ARMY_LSE_USD','DFND_MIL_EUR','DFND_AEX_EUR','DFND_PAR_EUR','MDAX_PAR_EUR','MDX_FRA_EUR','MD4X_BER_EUR','MD4X_STU_EUR','MD4X_MUN_EUR']))
