"""Validazione cronologica espansiva con penalità scelte solo internamente."""
from base import *
def nested(h,mask,X,y):
    # Somme finite, senza alterare la posizione temporale di date non coperte.
    eligible=mask&np.isfinite(X).all(1)&np.isfinite(y)
    lam=np.array([.1,1.,10.])
    n=len(h);p=np.full((n,3),np.nan);sel=np.full(n,-1,int)
    ref=np.full(n,np.nan);end=np.full(n,-1,int)
    def fit(b):
        ix=np.flatnonzero(eligible&(h+7+5<=h[b]))
        if len(ix)<13:return
        assert h[ix[-1]]+12<=h[b]
        tr=X[ix];m=tr.mean(0);s=tr.std(0);s[s<1e-12]=1
        tr=(tr-m)/s;mu=y[ix].mean()
        K=tr.T@tr/len(ix);w=tr.T@(y[ix]-mu)/len(ix)
        beta=np.linalg.solve(K[None]+lam[:,None,None]*np.eye(len(K)),np.broadcast_to(w[None,:,None],(3,len(w),1)))[:,:,0].T
        z=slice(b,b+13)
        p[z]=mu+((X[z]-m)/s)@beta
        ref[z]=mu
        iv=ix[np.isfinite(p[ix]).all(1)]
        if len(iv)>=13:
            loss=((p[iv]-y[iv,None])**2).mean(0)
            sel[z]=loss.argmin();end[z]=h[ix[-1]]+7
    first=np.flatnonzero(np.searchsorted(h[eligible],h-12,side='right')>=13)
    if len(first):
        # Allineare il primo riesame esterno alla maturazione delle prime 13 convalide.
        have=np.flatnonzero(eligible&(np.arange(n)>=first[0]))
        ext=np.flatnonzero(np.searchsorted(h[have],h-12,side='right')>=13)
        point=ext[0] if len(ext) else n
        for b in list(range(first[0],point,13))+list(range(point,n,13)):fit(b)
    test=(sel>=0)&mask&np.isfinite(X).all(1)
    assert (end[test]+5<=h[test]).all()
    return np.where(test,p[np.arange(n),sel],np.nan),np.where(test,ref,np.nan),sel,end
def policy(h,mask,F,D,check=False):
    a,b,p=F
    y=np.column_stack([(D['c1'][k]+D['c2'][k])*.5 for k in ['exit','enter']]+[D[s]['pnl'] for s in scs[:2]])
    result=[]
    for j,x in enumerate([a,b,p,p]):
        u=nested(h,mask,x,y[:,j])
        if check:
            for n in (74,152,218):
                if n>len(h):continue
                cut=nested(h[:n],mask[:n],x[:n],y[:n,j])
                for s,t in zip(u,cut):np.testing.assert_allclose(s[:n],t,equal_nan=True,rtol=0,atol=1.e-9)
        result.append(u)
    est,base,sel,end=[np.array(t).T for t in zip(*result)]
    good=np.isfinite(est).all(1)
    gate={'media':(base[:,2:]>0).all(1),'uscita':est[:,0]>0,'doppia':(est[:,:2]>0).all(1),
          'saldo':(est[:,2:]>0).all(1)}
    return {k:v&good for k,v in gate.items()},dict(test=good,y=y,est=est,base=base,sel=sel,end=end)
def calculate(m,g,e,f,raw,turn,div):
    d=read(m,g);o=setup(m,g,d,e,f,raw,turn);u=o['u'];h=o['h']
    for holder in (['G1','Z','Zq'] if 'z' in o else ['G1']):
        if holder=='G1':a=o['a'];c=o['cur'];mask=np.ones(len(u),bool)
        else:
            a=o['z'];c=o['cz']
            mask=(o['nz']>0)&(c>=0)&e['ok'][h-1,a]
            c=c.clip(min=0)
        units=o['nz'] if holder=='Zq' else np.floor(9500/e['op'][h-1,a])
        sets={k:econ(e,d,o,div,a,c,o[k],o['B' if k.startswith('B') else 'G'],units,mask) for k in ('L','C','D','BL','BD')}
        if holder=='G1' and g=='FULL':
            for sc in scs:
                with np.load(P/(m+'_'+sc+'_pnl.npz')) as w:
                    for idx,tag in [(4,'BL'),(5,'L')]:
                        np.testing.assert_array_equal(w['pnl'][:,idx],sets[tag][sc]['pnl'])
                        np.testing.assert_array_equal(w['trade'][:,idx],sets[tag][sc]['trade'])
        D=sets['D']
        F=feature(e,d,o,raw,a,c,D['b'])
        gates,w=policy(h,mask,F,D,g=='FULL')
        riskv=risk(e,raw,h,a,D['b'])
        ar=dict(h=h,u=u,days=e['days'][h],mask=mask,a=a,c=c,units=units,dest=o['G'],rip=o['rip'],risk=riskv,**w)
        ar.update({'gate_'+k:v for k,v in gates.items()})
        for k,r in sets.items():
            ar[k+'_want']=r['want'];ar[k+'_b']=r['b']
            for sc in scs:
                for key,v in r[sc].items():
                    ar[k+'_'+sc+'_'+key]=v
        for period,ix in parts(m,d).items():ar['p_'+period]=ix[u]
        np.savez(Q/f'{m}_{g}_{holder}.npz',**ar)
        if g=='FULL':print(m,g,holder,len(u),mask.sum(),w['test'].sum(),flush=True)
if __name__=='__main__':
    for m in sys.argv[1:] or ['TR','USA','EU']:
        e,f,t=data(m);raw,turn=panel(e);div=e['div'].cumsum(0)
        for g in groups:calculate(m,g,e,f,raw,turn,div)
        print(m,'ok',flush=True)
