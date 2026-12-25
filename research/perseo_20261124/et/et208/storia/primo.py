"""Confronta le origini con i piani usati in gestione. Ricrea il primo segnale autonomo dal prefisso."""
from donatore import *
q=pd.read_csv(R/'traccia105.csv',parse_dates=['date','piano'])
cc=np.load('et208/f7/coppie.npz')
cat=np.load(F/'corrette/TR.npz')['names']
np.testing.assert_equal(cat[cc['C_pre'][-1]],q[['a','b']].values)
np.testing.assert_equal(cat[cc['A_pre'][-1]],q[q.kind=='M'][['AP1','AP2']].values)
day=q.date.min()
def ordine(m):
 b=np.load(F/f'corrette/{m}.npz');h=pd.DataFrame(b['close'],columns=b['names'],index=pd.DatetimeIndex(b['dates']))
 h=h[h.index<day].tail(400)
 ok=h.iloc[-1].notna()&(np.log(h.tail(127)).diff().count()>=100)
 v=(h.iloc[-1]/h.iloc[-64]-1).where(ok).dropna().sort_values(ascending=False,kind='stable')
 return h,v
MARKET_FACTOR={'USA':'SPY','TR':BM}
s=(P/'u76/selection.py').read_text()
exec(s[s.index('def unique_best'):s.index('def opportunity')])
h,v=ordine('TR');a,u=ordine('USA')
lead,_=tracking(h,a,'TR',day,list(u.index[:2]),h.columns.isin(v.index))
pair=[]
for i,t in enumerate(lead):
 if t is None or t in pair:t=next(x for x in v.index if x not in pair and (i or x!=lead[1]))
 pair.append(t)
assert pair==q.loc[0,['AP1','AP2']].tolist() and list(v.index[:2])==q.loc[0,['AL1','AL2']].tolist()
pd.DataFrame(dict(leader=u.index[:2],ultimo_USA=a.index[-1],n_USA=len(u),locale=v.index[:2],ultimo_TR=h.index[-1],n_TR=len(v),equivalente=lead,coppia=pair)).to_csv(R/'primo.csv',index=False)
