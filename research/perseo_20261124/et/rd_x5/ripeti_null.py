from base import *
v=pd.concat([pd.read_csv(Q/f'null{i}.csv') for i in range(1,5)])
assert len(v)==512
for h in (5,21):v['Sharpe'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
rows=[]
for k in [x for x in v if x not in ('m5','s5','m21','s21')]:
    a=v[k];z=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    rows.append(dict(metrica=k,n=len(a),media=a.mean(),t=z,p=student.sf(abs(z),len(a)-1)*2))
df=pd.DataFrame(rows).sort_values('p')
df['p_Holm']=np.minimum(1,np.maximum.accumulate(df.p.to_numpy()*np.arange(len(df),0,-1)))
save(df,'replica_rumore_prob');print(df.to_string(index=False),flush=True)
assert df.p_Holm.min()>.05
(P/'replica_prob.ok').write_text('ok')
