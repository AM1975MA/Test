"""Omissioni singole. Per ogni prova eliminare soltanto la data di revisione indicata."""
from casi import *
from copy import copy
def one(i):
    key='salta_'+p.date[i]
    v=p.drop(index=i).reset_index(drop=True)
    b=copy(b0);b.ix=np.delete(b0.ix,i);b.events=[]
    for event in b0.events:
        if event.e==i:continue
        ee=copy(event);ee.e-=int(ee.e>i)
        if ee.e<len(b.ix)-1:ee.end=b.ix[ee.e+1]
        else:ee.end=len(b.ds)
        b.events.append(ee)
    assert len(b.events)==104 and len(b.ix)==105
    z=copy(z0);z.ix=b.ix;z.test=z.ix>=z.start;z.first=z.ix[z.test][0];z.cut=np.delete(z0.cut,i)
    env=dict(globals(),piano=lambda k:v,hist=lambda pairs:(b,fn),init=lambda *args:z)
    exec(inspect.getsource(run),env)
    env['run'](key)
if __name__=='__main__':
    p=getp();b0,fn=hist(p);z0=init(b0,p)
    ii=p.index[p.date.str[:7].duplicated()&(p.index>1)].tolist();assert len(ii)==23
    for i in ii[int(sys.argv[1])::int(sys.argv[2])]:one(i)
