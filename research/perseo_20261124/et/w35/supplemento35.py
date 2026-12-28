"""Esplorazione registrata separatamente a seguito della rara attivazione del veto W35."""
from motore35 import *
from lettura35 import aggregate
from stima35 import prev
names=['Q_R','G_R','CALO','LENTO','RAPIDO','LENTO_U','REL_R']
def crea(src,a,end):
    ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
    ref=a['null'][:,:,12];rec=a['f'][:,:,12]
    ok=(a['caduta']<=np.log(.97))&np.isfinite(rec)
    high=ok&(rec>ref);low=ok&(rec<ref)
    b={k:tuple(v.copy() for v in x) for k,x in src.items()}
    for k in ['Q_R','G_R']:
        pl=b[k]
        for j in [0,1,7]:
            z=pl[j][:end];z[high[r]]=b['TEMPI'][j][:end][high[r]]
    neg=low&(a['U']<0)
    for k,mask in zip(names[2:],[ok,low,high,neg,neg]):
        pl=[x.copy() for x in b['RELATIVA' if k=='REL_R' else 'TEMPI']]
        pl[1][:end]=np.minimum(pl[1][:end],b['TEMPI'][1][:end]*np.where(mask[r],.5,1.))
        b[k]=tuple(pl)
    return {k:b[k] for k in names},[ok,low,high,neg]
def single(m,g):
    z,d,fer,state,dist=mot.setup(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(q/f'stime_{g}_{m}.npz') as ar:a={k:ar[k] for k in ['ix','f','null','caduta']}
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        a['U']=ar['U'];ids=ar['ids'];weights=ar['pesi'];ref={j:ar['v'+str(j)] if j==0 else ar['v'+str(j)][ar['r'+str(j)]] for j in range(7)}
    src,_=liq.R.proposte(z,d,fer,state,dist,end)
    base={'TEMPI':src['TEMPI']}
    for label,method in [('Q_R','SENZA_VETO'),('G_R','GRADI'),('RELATIVA','RELATIVA')]:
        pl=[x.copy() for x in src['TEMPI']];i=nomi.index(method)
        pl[0][:-1]=ids[i];pl[1][:-1]=weights[i];pl[7][:-1][ids[i]!=ids[1]]=0
        if label=='G_R':
            ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
            u=a['U'][r]
            pl[1][:-1]=fer*np.where(u< -2*cost,0,np.where(u< -cost,.5,1))
        base[label]=tuple(pl)
    book,flags=crea(base,a,end)
    cut=mo[48];sz=sum(a['ix']<cut)
    small,_=crea({k:tuple(x[:cut+1] for x in pl) for k,pl in base.items()},{k:v[:sz] for k,v in a.items()},cut)
    for k in names:
        for xx,yy in zip(book[k],small[k]):np.testing.assert_equal(xx[:cut],yy[:cut])
    data=[];coverage=[];maxer=0;number=0
    ix=a['ix'];L,ap=bank[m]
    for label,flag in zip(['calo','lento','rapido','lento_U'],flags):
        row,col=np.nonzero(flag&(fer[ix]>0));t=ix[row];jj=ids[1,t,col];ok=t+5<=end
        u=np.minimum(t+5,end);gross=ap[u,jj]/ap[t,jj]-1
        path=L[np.minimum(t[:,None]+np.arange(5),end-1)+64,jj[:,None]]
        good=ok&np.isfinite(path).all(1);actual=path.max(1)>=L[t+58,jj]
        coverage.append([m,g,label,len(t),sum(good),sum(actual[good]),np.mean(actual[good]),np.nanmean(gross[ok])*100])
    for j,scen in enumerate(scene):
        start=mo[24 if j==5 else 48 if j==6 else 0]
        real=scen if j<5 else 'positivo'
        vv=[];checks=[];ss=[]
        for k in names:
            pl=book[k]
            v,f,lim,er,_=run(m,k,pl,start,end,real,{})
            assert keep_all(z,f)
            maxer=max(maxer,er);number+=len(f);vv.append(v)
            checks.append(hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest())
            baseline='QUATTRO' if k=='Q_R' else 'GRADI' if k=='G_R' else 'RELATIVA' if k=='REL_R' else 'TEMPI'
            h=nomi.index(baseline)
            changed=((pl[0][:-1]!=ids[h])|(pl[1][:-1]!=weights[h]))&(fer>0)
            ss.append([len(f),f['fee'].sum(),int(changed[ix].sum()),h])
        nums=metric(np.concatenate([ref[j],np.stack(vv)]),days[start:])
        for i,k in enumerate(names):
            meta=dict(area=m,gruppo=g,scenario=scen,metodo=k,ordini=ss[i][0],costi=ss[i][1],variazioni=ss[i][2],base=nomi[ss[i][3]],impronta=checks[i])
            for name,val in nums.items():
                x=val[len(nomi)+i]
                meta.update({name:x,'d'+name:x-val[0],'t_'+name:x-val[1],'vs_'+name:x-val[ss[i][3]]})
            data.append(meta)
    return data,coverage,[m,g,49,number,maxer]
def keep_all(z,f):return z['keep'][f['id']].all()
def job(g):return [single(m,g) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    bank={m:prev.loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        x,y,z=zip(*sum(pool.map(job,sys.argv[1:] or gruppi,chunksize=1),[]))
    df=pd.DataFrame(sum(x,[]));audit=pd.DataFrame(z,columns='area gruppo conti ordini erroreNAV'.split())
    print(df.shape,audit.ordini.sum(),audit.erroreNAV.max())
    if not sys.argv[1:]:
        save('contiB',audit);save('cataloghiB',df.query("gruppo=='FULL'").drop(columns='impronta'))
        save('coperturaB',pd.DataFrame(sum(y,[]),columns='area gruppo fascia interventi validi recuperi quota rendimento5_pp'.split()))
        df.to_csv(q/'universiB.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        w=df.query("gruppo!='FULL'").copy()
        w['entrambi']=(w.dCalmar>1.e-9)&(w.dSortino>1.e-9)
        w['migliora']=(w.vs_Calmar>1.e-9)&(w.vs_Sortino>1.e-9)
        g=w.groupby(['area','scenario','metodo','base'],sort=False)
        assert (g.size()==30).all()
        save('panieriB',pd.concat([g[['dCalmar','dSortino','t_Calmar','t_Sortino','vs_Calmar','vs_Sortino']].median(),g[['entrambi','migliora','variazioni']].sum()],axis=1).reset_index())
