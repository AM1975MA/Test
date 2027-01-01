from market import *
x=pd.read_csv(O/'universi.csv')
x['misurati']=x.comprati-x.mancanti
x['solo_misurati']=100*x.due/x.misurati
x['massimo_uscite']=100*(x.due+x.mancanti)/x.n
assert (x.due<=x.misurati).all()
save(x[['area','mese','universo','n','misurati','mancanti','oltre2_pct','solo_misurati','massimo_uscite']],'limiti')
t=x.query("area=='TR' and universo=='gruppi' and mese<'2024' and Z<0")
assert len(t)==11 and t.massimo_uscite.max()<25
print(t[['oltre2_pct','solo_misurati','massimo_uscite']].mean(),t.massimo_uscite.max())
