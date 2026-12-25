from motore import *
D=Path('W04');ix=mo[27:-1]+1;st=mo[27];years=(dates[-1]-dates[st]).days/365.2425
sg=pd.read_csv(D/f'piani_{m}.csv',parse_dates=['data'])
p={k:sg[sg.metodo==k][['a','b']].values[-55:] for k in ('R','C63')}
h=pd.read_csv(D/f'assetti_{m}.csv')
assert np.array_equal(pd.to_datetime(h.data).values,dates[ix].values)
results=[];series=[];audit=[];events=[]
for k,tag in [('R','R'),('C63','C')]:
 pair=p[k]
 for reserve in ['R','C','no']:
  info=np.c_[h['peso_'+tag],np.zeros(55) if reserve=='no' else h['riserva_'+reserve]]
  for sc in ['base','insieme']+(['stress'] if whole else []):
   v,o,rec=run(ix,pair,sc,info=info)
   if reserve==tag:
    ref=pd.read_csv(D/f'risultati_{m}.csv').query('metodo==@k and scenario==@sc').iloc[0]
    assert abs(ref.saldo-v[-1])<1e-6
   if sc=='base':
    for j in range(1,len(ix)):
     end=int(ix[j])
     short,od,_=run(ix[:j],pair[:j],end=end,info=info[:j])
     err=abs(short-v[:end+1]).max()
     assert err<1e-6 and np.array_equal(od,o[o['day']<end])
     audit.append([m,tag,reserve,dates[end].date(),len(od),err])
   x=v[st:]
   results.append(dict(area=m,nomi=tag,riserva=reserve,scenario=sc,cagr=100*np.expm1(np.log(x[-1]/10000)/years),dd=100*(1-x/np.maximum.accumulate(x)).max(),saldo=x[-1],**rec))
   for j,r in zip(mo[27:],np.diff(np.log(v[mo[27:]]))):series.append([m,tag,reserve,sc,str(dates[j].to_period('M')),r])
   for f in o:events.append([m,tag,reserve,sc,dates[f['day']].date(),names[f['id']],f['quantity'],f['price'],f['fee'],f['stop']])
pd.DataFrame(results).to_csv(D/f'riserva_{m}.csv',index=False)
pd.DataFrame(series,columns='area nomi riserva scenario mese log'.split()).to_csv(D/f'flussi_{m}.csv',index=False)
pd.DataFrame(audit,columns='area nomi riserva data ordini errore'.split()).to_csv(D/f'tagli_{m}.csv',index=False)
pd.DataFrame(events,columns='area nomi riserva scenario giorno ticker quantita prezzo costo stop'.split()).to_csv(D/f'eventi_{m}.csv',index=False)
print(m,len(audit),flush=True)
