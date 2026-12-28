"""W40B. Diagnosi dell'intercetta e attesa intermedia dopo la prima lettura dei cataloghi."""
from motore40 import *
tags=['ZERO','PENDENZA','NEUTRA']
def altro(v,a,h,met):
    if met!='NEUTRA':return scelta(v,a,1,h,1)
    L=v[1,:,:,0];E=v[1,:,:,1+a];H=h or np.maximum(5.,v[2,:,:,1+a]*.10)
    cash=np.minimum(L,L-E);att=cash>0
    value=np.where(att,cash,E-H)
    good=np.isfinite(E)&np.isfinite(L)&(value>0)
    value=np.where(good,value,-np.inf)
    code=np.where(good,np.where(att,4,2)+np.array([0,4]),0)
    op=np.zeros((len(L),4),np.uint8)
    op[:,0]=np.where(value[:,0]>=value[:,1],code[:,0],code[:,1])
    op[:,1]=code[:,1];op[:,2]=code[:,0]
    return op
def cambia(fore,ix,mo,log,met):
    v=fore.copy()
    if met=='ZERO':v[:,1]=np.where(fore[:,0]==0,0.,fore[:,1])
    if met=='PENDENZA':
        v[:,1]=v[:,0]
        for line in log:
            j,s,_,n=map(int,line[:4]);b=line[4:7];alpha=line[7:10];en=mo[mo.searchsorted(s)+1]
            mask=(s<=ix)&(ix<en)
            v[j,1,mask]=v[j,0,mask]*b
            np.testing.assert_equal(v[j,1,mask]+alpha,fore[j,1,mask])
    return v
def bookB(fore,ix,mo,log,met):
    v=cambia(fore,ix,mo,log,met)
    table=np.zeros((len(cfg),len(ix),4),np.uint8)
    for i in indices(q=1,k=1):table[i]=altro(v[cid[i]],cfg[i,3],cfg[i,5],met)
    return table
def single(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'pred_{g}_{m}.npz') as ar:log=ar['cal']
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        ref=ar['score'];assert np.array_equal(ar['keep'],z['keep'])
    cut=mo[48];n=sum(ix<cut)
    vals=[];sig=[];rows=[];sel=[];score=[];names=[];options0=options(fore)
    for met in tags+['QUALITA','PRUDENTE','GREZZA']:
        if met in tags:
            k=indices(q=1,k=1);book=bookB(fore,ix,mo,log,met);i0=fixed['QUALITA']
            mini=bookB(fore[:,:,:n],ix[:n],mo[:49],log[log[:,1]<cut],met)
            np.testing.assert_equal(mini,book[:,:n])
            vv=np.stack([simulate(m,rules(ps,ix,end,alt,book,i,mo),ix,end,z['keep'])[0] for i in k])
            mat=np.zeros((82,len(k)))
            for l in range(25,82):
                u=mo[max(0,l-1-36)];r=mo[l-1]
                assert r<=mo[l]-18
                stat=metric(vv[:,u:r+1],days[u:r+1])
                mat[l]=np.clip(stat['Calmar'],-5.,5.)+.5*np.clip(stat['Sortino'],-5.,5.)
        else:
            book=options0;i0=fixed[met];k=indices(q=cfg[i0,4],k=cfg[i0,6]);mat=ref[:,k]
        assert len(k)==48;pick=k[mat.argmax(1)];sel.append(pick);score.append(mat)
        for label,i in [(met,i0),(met+'_R',pick)]:
            v,f,lim,er,act,held,pl=simulate(m,rules(ps,ix,end,alt,book,i,mo),ix,end,z['keep'])
            tiny=rules(ps,ix[:n],cut,alt[:n],book[:,:n],i if np.ndim(i)==0 else i[:48],mo[:49])
            vx,fx,_,_,ax,hx,_=simulate(m,tiny,ix[:n],cut,z['keep'])
            assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
            assert np.array_equal(ax,act[:n]) and np.array_equal(hx,held[:n])
            r=w.record(m,g,label,'cap_rit',f,v,lim,w.exposure(m,v,f),days)
            r['E']=int(np.isin(act,[2,6]).sum());r['L']=int(np.isin(act,[4,8]).sum())
            if label in fixed:assert r['impronta']==prior.loc[m,g,label]
            if label=='QUALITA_R':assert r['impronta']==prior.loc[m,g,'calibra_1']
            if label=='GREZZA_R':assert r['impronta']==prior.loc[m,g,'calibra_0']
            names.append(label);rows.append(r);vals.append(v);sig.append(act)
    np.savez_compressed(Q/f'ext_{g}_{m}.npz',v=vals,act=sig,nomi=names,pick=sel,score=score)
    print(g,m,flush=True)
    return rows
if __name__=='__main__':
    prior=pd.read_csv(Q/'universi.csv.gz').query('scenario=="cap_rit"').set_index(['area','gruppo','metodo']).impronta
    data=batch(single)
    if not sys.argv[1:]:
        a=pd.DataFrame(sum(data,[]));priv('universiB',a)
        salva('cataloghiB',a[a.gruppo=='FULL'].drop(columns=['impronta']))
