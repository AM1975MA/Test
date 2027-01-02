from prova4 import *
def traccia(e,f,m):
    v={}
    for k,key in [('base','B0'),('k','K0')]:
        code=(U/(key+'.py')).read_text().replace('pending[j]=target[j];miss+=1','pending[j]=target[j];miss+=1;res.append((j,k,wanted,delta))')
        c={'res':[]};exec(code,c);v[k]=c
    test,_=setup(e,'FULL',{k:(f[k][0],c['prepara']) for k,c in v.items()})
    rows=[]
    for k in ['G6B','RQK','WB','W','WBK','WI']:
        L=v['k' if k.endswith('K') else 'base']['res'];L.clear()
        y,o,c,err,stat=test('v2',k,py=True)
        verify(y,o,m['v2'+k],m['v2'+k+'o'])
        assert len(L)==stat[:,3].sum()
        idx=np.array(sorted(L),dtype=int)
        np.testing.assert_array_equal(np.bincount(idx[:,1],minlength=len(y)),stat[:,3])
        cuts=np.r_[0,np.flatnonzero((np.diff(idx[:,0])!=0)|(np.diff(idx[:,1])!=1))+1,len(idx)]
        d=np.diff(cuts);n=np.unique(idx[:,1]).size
        rows.append(dict(mod=k,episodi=len(d),giorni=n,richieste=len(L),senza_scambio=(idx[:,3]==0).sum(),media=d.mean(),mediana=np.median(d),p90=np.quantile(d,.90),massimo=d.max(),almeno5=(d>=5).sum()))
        save4(pd.DataFrame(idx,columns=['id','k','target_delta','delta']),k+'_attese',True)
    save4(rows,'attese')
def ometti(e,fn,p,m):
    a=p['ids'];w=p['W'];covered=np.zeros_like(w,bool)
    res=[];reg={};z=m['FULLv2G6B'];b=m['FULLv2WB'];r=m['FULLv2RQK']
    for ix,v in enumerate(m['events']):
        i,j,d=map(int,v[[0,1,6]])
        if d<0:continue
        mask=(a==j)&(w==d);assert mask[i].any()
        stop=np.flatnonzero(~mask[i:].any(1))
        t=i+stop[0] if len(stop) else len(w)
        mask[:i]=False;mask[t:]=False
        assert not (mask&covered).any()
        covered|=mask
        ids=w.copy();ids[mask]=a[mask]
        assert not ((ids[:,0]==ids[:,1])&(p['w']>0).all(1)).any()
        y,o,_,err,stat=fn('v2','WB',ids,True)
        x=monthly(y,e['mo']);q=score(x,z)
        reg[str(ix)]=y;reg[str(ix)+'o']=o
        res.append(dict(piano=e['days'][i],sedute=mask.sum(),effetto_euro=m['v2WB'][-1]-y[-1],saldo_senza=y[-1],r22_senza=perf(x[M22]),r47_senza=perf(x[M47]),r13_senza=perf(x[M13]),d13_rel=perf((x-z)[M13]),d_w=100*(y[-1]/m['v2W'][-1]-1),tutti=int(q['passa2'] and perf(x[M47])>perf(r[M47]))))
    np.testing.assert_array_equal(covered,w!=a)
    save4(res,'omissioni');np.savez_compressed(U/'omissioni.npz',**reg)
def sensitivity(f):
    rows=[];mat={}
    for area_ in AREAS:
        e=area(area_);market(e);mo=e['mo']
        m=load(U/(area_+'_full.npz'));fn,p=setup(e,'FULL',f)
        if area_=='TR':
            traccia(e,f,m);ometti(e,fn,p,m)
        orig=e['pp']['FULL_Z_q']
        h=sim(e,'FULL')[0]
        y0,o0=h('v2',orig,audit=True,python=True)
        for tag,nav,q in [('WZ2',y0,orig),('WB2',m['v2G6B'],p['q'])]:
            ids,ev=assign(e,'FULL',p['ids'],p['w'],q,{'c1':nav})
            for t in (64,231,574,896,1339,1602):
                prefix={k:(e[k][:t] if k in ['op','med','r','cnt','days','ok'] else e[k]) for k in ['op','med','r','cnt','days','ok','meta','family','bm','m']}
                iv,_=assign(prefix,'FULL',p['ids'][:t],p['w'][:t],q[:t],{'c1':nav[:t]})
                np.testing.assert_array_equal(ids[:t],iv)
            y,o,c,err,stat=fn('v2','WB',ids,True)
            key=area_+tag
            x=monthly(y,mo);z=m['FULLv2G6B'];rq=m['FULLv2RQK']
            mat[key]=x;mat[key+'y']=y;mat[key+'o']=o;mat[key+'i']=ids;mat[key+'e']=ev
            rec=basic(y,mo);passed=score(x,z)['passa2'] and perf(x[M47])>perf(rq[M47])
            rows.append(dict(area=area_,mod=tag,**rec,d13_rel=perf((x-z)[M13]),d_saldo_rel=perf(x-z),sostituzioni=(ev[:,6]>=0).sum(),sedute_diverse=(ids!=p['W']).any(1).sum(),obiettivi=int(passed),giorni_residuo=(stat[:,3]>0).sum()))
    save4(rows,'ombra');np.savez_compressed(U/'ombra.npz',**mat)
    m=load(U/'TR_full.npz');z=m['FULLv2G6B']
    tags=ALL4+['WZ2','WB2']
    X=np.stack([m['FULLv2'+k]-z for k in ALL4]+[mat['TR'+k]-z for k in tags[-2:]],axis=1)
    rng=np.random.default_rng(20270102);ix=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    sims=X[ix].sum(1);mu=X.sum(0);se=sims.std(0,ddof=1);assert se.min()>0
    q=np.quantile(np.max(abs((sims-mu)/se),axis=1),.95)
    save4(dict(mod=tags,base='G6B',saldo_pct=100*np.expm1(mu),basso95=100*np.expm1(mu-q*se),alto95=100*np.expm1(mu+q*se),distinti=np.unique(X,axis=1).shape[1]),'banda12')
if __name__=='__main__':sensitivity(builds())
