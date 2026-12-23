from yahoo import *
s=pd.read_csv(T/'da_verificare.csv')
syms=s[s.area=='EU'].symbol.tolist()
syms+=['EXV3.DE','EUNL.DE','XWD1.DE','DBXD.DE','540J.DE','EXSA.DE','SPY5.DE']
with cf.ThreadPoolExecutor(3) as ex:
 for a in ex.map(get,syms):print(*a,flush=True)
