import fit8 as f
from fit8 import *
from inspect import getsource
f.levels=levels+[96,128,192,256]
exec(getsource(fit).replace('range(65)','range(257)').replace('ep==64','ep==256'),f.__dict__)
def run(m,part,nparts):
    q=load('priv8/'+m+'.npz');orig=load('priv8/'+m+'_G.npz')
    for j in range(10+part,55,nparts):
        tr,te,w,u=dateset(q,j);X,B=standard(q,'G',tr,te,w)
        Y=T.eye(3)[q['y'][tr]];W=T.tensor(w,dtype=T.float32)
        a,b=[f.fit(X,B,Y,W,u,s) for s in [147,347]]
        pp=(a[0]+b[0])/2;train=(a[1]+b[1])/2
        np.testing.assert_array_equal(pp[:,:len(levels)],orig['p'][te])
        np.testing.assert_array_equal(train[:len(levels)],orig['train'][j])
        np.savez('priv8/x'+m+str(j)+'.npz',p=pp,train=train)
        print(m,j,flush=True)
def combine():
    rows=[];curves=[]
    for m in areas:
        q=load('priv8/'+m+'.npz');n=len(q['ids']);ptr=q['ptr'];y=q['y']
        P=np.full((n,len(f.levels),3),np.nan);sel=np.full((n,3),np.nan)
        for j in range(10,55):
            r=load('priv8/x'+m+str(j)+'.npz');P[ptr[j]:ptr[j+1]]=r['p']
            if j<21:continue
            tr,te,w,u=dateset(q,j);va=tr[u>=10];v=q['j'][va]
            W=1/np.bincount(v)[v];W/=W.sum()
            ll=W@(-np.log(P[va,:,y[va]].clip(1e-12)))
            h=np.flatnonzero(ll<=ll.min()+.001)[0];sel[te]=P[te,h]
            rows.append(dict(area=m,date=q['dates'][j],epoch=f.levels[h],steps=r['train'][h,1],val=ll[h]))
            for i,ep in enumerate(f.levels):curves.append(dict(area=m,date=q['dates'][j],epoch=ep,train=r['train'][i,0],val=ll[i],selected=int(i==h)))
        p=sel[ptr[21]:];p/=p.sum(1,keepdims=True)
        assert np.isfinite(p).all()
        np.savez_compressed('priv8/'+m+'_ext.npz',p=p,paths=P[ptr[21]:])
    save(rows,'extended_choices');save(curves,'extended_traces')
if __name__=='__main__':
    if len(sys.argv)==1:combine()
    else:run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
