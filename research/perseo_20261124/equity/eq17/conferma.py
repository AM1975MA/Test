from yahoo import *
syms=['EUIN.DE','UINF.DE','CEBW.DE','CEBX.DE','6AQQ.DE','EMNE.DE','MD4X.DE','V50A.DE','ETLS.DE','UET0.DE','XGEN.DE','XFNT.DE','XNGI.DE','XNNV.DE']
syms+=pd.read_csv(T/'da_verificare.csv').query("motivo=='fonte assente'").symbol.unique().tolist()
with cf.ThreadPoolExecutor(4) as ex:
 for a in ex.map(get,syms):print(*a,flush=True)
