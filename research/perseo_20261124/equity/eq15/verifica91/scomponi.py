"""Diagnostica aggiuntiva. Otto combinazioni fattoriali a coppie e calendario originali."""
from pathlib import Path
src=Path('eq15/replay.py').read_text().split("  if tag in ('F','K'):")[0].replace("for name in ['L','P']:","for name in ['P']:")
src+="""
  from itertools import product,permutations
  frozen=dict(np.load(T/'fissoK.npz'))
  wd=V['w'][:,1].copy();ad=V['alert'].copy();dd=q['dist']
  perf=[];attr=[]
  for shift in [0,48]:
   allruns={}
   for combo in product([0,1],repeat=3):
    i,j,k=combo
    V['w'][:,1]=frozen['w'] if i else wd
    V['alert']=frozen['alert'] if j else ad
    q['dist']=frozen['dist'] if k else dd
    ret=[]
    for h in range(91):
     row,nav,f,ac=test(1,h,0,m[shift],n-1,'part')
     ret.append(row['cagr'])
     if sum(combo) in (0,3):
      ref=np.load(T/('eq15_'+('K' if i else 'S')+'P'+str(shift)+'.npy'),mmap_mode='r')
      np.testing.assert_array_equal(nav[m[shift:]],ref[h,1,0])
    allruns[combo]=np.array(ret)
    perf.append([days[m[shift]].year,i,j,k,ret[-1],np.median(ret[:-1])])
   phi=np.zeros((3,91))
   for perm in permutations(range(3)):
    v=[0,0,0]
    for k in perm:
     u=allruns[tuple(v)];v[k]=1
     phi[k]+=(allruns[tuple(v)]-u)/6
   np.testing.assert_allclose(phi.sum(0),allruns[1,1,1]-allruns[0,0,0],atol=1e-12)
   for label,x in zip(['DIN','O7','freno'],phi):
    attr.append([days[m[shift]].year,label,x[-1],np.median(x[:-1]),sum(x[:-1]>0)])
  export(pd.DataFrame(perf,columns='origine DIN_fisso O7_fisso freno_fisso cagr mediana'.split()),'combinazioni')
  export(pd.DataFrame(attr,columns='origine blocco contributo mediana positivi'.split()),'attribuzione')
"""
exec(src)
run('S')
