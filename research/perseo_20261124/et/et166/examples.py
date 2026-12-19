from build import *
for m in ['USA','EU','TR']:
 days,names,o,c,v=prices(m)
 rows=[]
 for j in range(24,58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(D/f'{m}{j}.npz')
  z=q['Z'][:,:,0];d=q['ymd'];symbols=names[p['tick']];grp=p['g'];end=q['end'];path=p['yi']
  for t in range(len(d)):
   for sign in [1,-1]:
    ix=np.flatnonzero(sign*z[t]>=1)
    if len(ix):
     k=ix[np.argmax(sign*z[t,ix])]
     rows.append([d[t],j,grp[k],symbols[k],sign,z[t,k],np.expm1(end[t,k])*100,path[t,k]*100])
 pd.DataFrame(rows,columns='date plan group ticker side z return_pct relative_log_area_pct'.split()).to_csv(D/f'examples_{m}.csv',index=False)
