"""Verifica indipendente dopo score.py, dalla radice della prova.
Ricalcola i rendimenti con le rettifiche locali D2 direttamente dall'archivio Q.
Usa medie successive per famiglia e mese, poi molteplicità dei rinnovi nei blocchi.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from audit_input import arr, ZipFile, np, pd

def equal(x,y):
    np.testing.assert_allclose(np.asarray(x,float),np.asarray(y,float),atol=6.e-7,rtol=0,equal_nan=True)

def returns(q,m,f):
    price=arr(q,'inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
    sessions=pd.DatetimeIndex(price['dates'])
    names=pd.Index(price['names'])
    np.testing.assert_array_equal(names,f['names'])
    op,cl,vol=[price[k].astype('float64') for k in ('open','close','volume')]
    for file in ['d_variazioni']+(['d_ottobre_locale'] if m=='TR' else []):
        patch=pd.read_csv(q.open('prova/data/'+file+'.csv'),float_precision='round_trip')
        for row in patch.loc[patch.market==m].itertuples():
            i,j=sessions.get_loc(row.day),names.get_loc(row.ticker)
            cl[i,j]=row.close
            if row.uso=='scambi':
                op[i,j],vol[i,j]=row.open,row.volume
    x=f['X']
    y=np.full(len(x),np.nan)
    for t,date in enumerate(f['dates']):
        start=sessions.get_loc(date)
        if start+20>len(sessions):
            continue
        take=np.flatnonzero(x[:,-1]==t)
        ids=x[take,1].astype(int)
        buy=op[start,ids]
        sell=cl[start+19,ids]
        valid=(buy>0)&(sell>0)&(vol[start:start+20,ids]>0).all(axis=0)
        y[take[valid]]=sell[valid]/buy[valid]-1
    old=np.load('priv2/y'+m+'.npy')
    np.testing.assert_allclose(y,old,atol=1.e-13,rtol=0)
    np.testing.assert_array_equal(np.abs(y)>=.03,np.abs(old)>=.03)
    np.testing.assert_array_equal(np.sign(y),np.sign(old))
    return y

def ba(C):
    with np.errstate(divide='ignore',invalid='ignore'):
        return 50*(C[...,0]/C[...,1]+C[...,2]/C[...,3])

def inference(m,dailies):
    check=pd.read_csv('s2/bands.csv').set_index(['m','block','contrast'])
    random=np.random.default_rng(17205)
    for L in (3,6):
        draws=random.integers(34,size=(5000,int(np.ceil(34/L))))
        counts=np.zeros((5004,34),int)
        counts[0]=1
        for i,k in enumerate([slice(0,12),slice(12,24),slice(24,34)],1):
            counts[i]=1;counts[i,k]=0
        for j in range(34):
            counts[np.arange(4,5004),(draws[:,j//L]+j%L)%34]+=1
        a={tag:ba(counts@mat) for tag,mat in dailies.items()}
        for name,v in {'A2-common':a['A2_dec']-a['common'],'O-common':a['O_dec']-a['common'],
                       'F7-cat':a['F7']-a['cat'],'interaction':a['HH']+a['LL']-a['HL']-a['LH']}.items():
            stats=check.loc[m,L,name]
            tail=np.nanpercentile(v[4:],[.625,99.375])
            equal([*v[:4],*tail,np.isnan(v[4:]).sum()],stats[['estimate','omit24','omit25','omit26','low','high','invalid']])

def verify(q,m):
    f=np.load('priv2/'+m+'.npz')
    x=f['X'];bits=f['bits'];group=f['groups']
    y=returns(q,m,f)
    ok=np.isfinite(y)
    big=ok&(np.abs(y)>=.03)
    up=y>0
    signal=x[:,4]>=0
    mon=x[:,-1].astype(int)
    ids=[*range(71,101),*range(171,201),*range(271,301),0]
    full=pd.concat([pd.read_csv(fn) for fn in ['priv2/baskets.csv','s2/catalog.csv']]).set_index(['m','group','basket']).sort_index()
    rr=pd.read_csv('priv2/rerank.csv').set_index(['m','group','basket']).sort_index()
    ref=pd.read_csv('s2/paired.csv').set_index(['m','contrast'])
    monthly={};total={};signs={}
    for i,k in enumerate(group):
        choice=(bits & (1<<i))!=0
        check=full.loc[m,k].loc[ids]
        cf=[]
        for accepted in (big,ok&(y!=0)):
            b,l=np.where(choice & accepted)
            frame=pd.DataFrame({'b':b,'d':mon[l],'f':x[l,2].astype(int),
                                'tp':up[l]&signal[l],'p':up[l],'tn':~up[l]&~signal[l],'n':~up[l]})
            byfamily=frame.groupby(['b','d','f'],sort=False).mean()
            daily=byfamily.groupby(level=['b','d']).mean()
            mat=daily.reindex(pd.MultiIndex.from_product([range(91),range(34)]),fill_value=0.).to_numpy().reshape(91,34,4)
            cf.append(mat)
        monthly[k]=cf[0][-1]
        total[k]=ba(cf[0].sum(axis=1))
        equal(total[k],check.BA)
        equal(ba(cf[1].sum(axis=1)),check.BA_nz)
        for tag,test in dict(n=np.ones(len(y),bool),obs=ok,ext=big,rise=big&up,
                             down=big&~up,up_calls=big&signal,correct=big&(signal==up)).items():
            equal((choice & test).sum(1),check[tag])
        if k in ('O_10','R10','RV10'):
            signs[k]=np.stack([np.add.reduceat((choice & test).astype(int),np.unique(mon,return_index=True)[1],axis=1)
                               for test in (ok,big&up,big&~up)])
    inference(m,monthly)
    for k in ['R10','RV10']:
        a,b=signs['O_10'],signs[k]
        both=(a[0]==10)&(b[0]==10)
        diff=(b[1]-b[2])-(a[1]-a[2])
        delta=10*(both*diff).sum(1)/np.where(both.any(1),both.sum(1),np.nan)
        check=rr.loc[m,k].loc[ids]
        equal(delta,check['diff'])
        equal(both.sum(1),check.months)
        equal(((diff>0)&both).sum(1),check.better)
        equal(((diff<0)&both).sum(1),check.worse)
        total['balance_'+k]=delta
    for tag in ref.loc[m].index:
        if tag=='interaction':
            v=total['HH']-total['HL']-total['LH']+total['LL']
        elif tag.startswith('balance_'):
            v=total[tag]
        else:
            left,right=tag.split('-')
            v=total[{'A2':'A2_dec','O':'O_dec'}.get(left,left)]-total[right]
        measured=ref.loc[m,tag]
        good=v[:-1][np.isfinite(v[:-1])]
        equal([v[-1],len(good),*np.percentile(good,[25,50,75])],measured[['cat','n','q1','med','q3']])
        equal([(good>0).sum(),(good<0).sum()],measured[['positive','negative']])
    print(f'{m} | Q validi {ok.sum()}/{len(x)}, estremi {big.sum()} | BA {total["cat"][-1]:.6f} F7 {total["F7"][-1]:.6f} | 2184 gruppi, 8 bande e 182 riordini verificati',flush=True)

if __name__=='__main__':
    with ZipFile('raw/ETF/Perseo_Q_Ricerca_20261213.zip') as q:
        for m in ['TR','EU','USA']:
            verify(q,m)
