from comune import *
def select():
 assert not (O/'sigillo.txt').exists()
 a,r,m=load('train')
 checks=np.expm1(a[:,:,:,C:].sum(axis=-1)/Y)
 assert abs(checks-a[:,:,:,0]).max()<1e-10
 log=np.ascontiguousarray(a[:,:,0,C:])
 q=np.max(np.stack([(np.quantile(a[:,:,:,1][:,m==z],.9,axis=1)-np.quantile(a[idc('UNICA'),m==z,:,1],.9,axis=0)).max(axis=1) for z in M]),axis=0)
 assert q.shape==(N,) and q[idc('UNICA')]==0
 rows=[]; lock={}
 for group in ['TUTTI','ESTERI','TR']:
  i=universe(m,group)
  for n in [22,34,46,58]:
   d=rank(log[:,i],m[i],n,a[:,i,0,1] if n==58 else None)
   d.insert(0,'origine',group);d.insert(1,'mesi',n)
   slot=group+'_'+str(n)
   lock[slot]=champion(d)
   if n==58 and group=='TUTTI':
    d['peggiorDeltaP90']=q
    lock['vincolo']=champion(d[q<=.01000000001])
    lock['cagr']=champion(d,'med')
   rows.append(d)
 save(pd.concat(rows),'selezione.csv')
 (O/'scelte.json').write_text(json.dumps(lock,indent=2)+'\n')
 (O/'sigillo.txt').write_text(hashlib.sha256((O/'scelte.json').read_bytes()).hexdigest()+'\n')
 print([(k,v,code(v)) for k,v in lock.items()])
if __name__=='__main__':select()
