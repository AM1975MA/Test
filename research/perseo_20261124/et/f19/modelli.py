"""F19 · Scelte interne cronologiche, separate per area, composizione e ritardo."""
import re
import numpy as np,pandas as pd
def settori(m):
    t=pd.read_csv('tmp8/data/W17/privato/universo.csv',keep_default_na=False).query('market==@m')
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ff:
        np.testing.assert_array_equal(t.ticker.values,ff['names'])
    voc={'BANCHE':'banks?|banking','ASSICURAZIONI':'insurance','DIFESA':'defen[cs]e|aerospace',
        'BIOTECH':'biotech(?:nology)?','SEMICONDUTTORI':'semiconductors?|chips','INTERNET':'internet',
        'TECNOLOGIA':'technology|software|tech','IMMOBILIARE':'real estate|reits?|property',
        'HEALTH_CARE':'health ?care|pharma(?:ceuticals)?','ENERGY':'energy|oil and gas',
        'FINANCIAL_SERVICES':'financials?|financial services','UTILITIES':'utilities','MATERIALS':'materials',
        'INDUSTRIALS':'industrials','TELECOM':'telecom(?:munications)?','AUTO':'automobiles?|automotive',
        'CONSUMER_STAPLES':'consumer staples','TITOLI_DI_STATO':'treasur(?:y|ies)|government bond[s]?',
        'oro fisico':'physical gold','gas naturale':'natural gas','WTI':'wti'}
    def tag(r):
        f=r.family.split('|')[0].strip().lower()
        g='IMMOBILIARE' if r.gruppo=='EU_REIT_PROPERTY' else r.gruppo
        if g and 'UNRESOLVED' not in g and g not in ('INDICE_AMPIO','WORLD_OPPORTUNITY','EU_QUALITY','EU_GROWTH'):
            return 's'+g
        for key,p in voc.items():
            if re.search(r'\b(?:'+p+r')\b',f):return 's'+key
        if not f or f in (r.ticker.lower(),r.symbol.lower(),r.isin.lower()) or 'unresolved' in f or re.fullmatch('[a-z]{2}[a-z0-9]{9}[0-9]',f):return ''
        return 'f'+f
    v=[tag(r) for r in t.itertuples()]
    return pd.factorize(np.asarray(v),use_na_sentinel=False)[0]*np.array([bool(z) for z in v])+np.array([0 if z else -1 for z in v]),np.array([z.startswith('s') for z in v])
def features(e,z):
    h,k,a,b,p,va,vb,cash,gain=z
    a,b,h,k=map(int,(a,b,h,k))
    op=e['op'];bm=int(e['bm'])
    def ret(j,r):
        return op[h-1,j]/op[h-r-1,j]-1 if h>r and e['ok'][h-r-1,j] and e['ok'][h-1,j] else 0.
    x=[1.,va/p,vb/p,cash/p,gain/.15]
    for j in (a,b):
        vol=e['med'][k,j]*e['pc'][k,j]
        x.append(np.log10(1+max(0.,vol)/p)-2.)
    for r,s in [(1,.02),(5,.04),(21,.08),(63,.15)]:
        u,v,w=ret(a,r),ret(b,r),ret(bm,r)
        x.extend((u/s,v/s,(u-v)/s,w/s))
    return np.clip(x,-3.,3.)
def train(z,x,y,mo,fam,limit=82):
    # y = spread a 3, vantaggio netto 1/3/5 e tre utilità asimmetriche
    n=len(z);p=7;h,k,a,b=z[:,:4].astype(int).T
    ids=np.column_stack([a,b])
    month=np.searchsorted(mo,h,'right')-1
    assert (np.diff(k)>0).all() and np.isfinite(x).all()
    sel=np.zeros((limit,3,p),int);nobs=np.zeros((limit,3),int)
    coef=np.zeros((limit,x.shape[1],p))
    forecasts=[np.full((n,r,p),np.nan) for r in [4,3,3]]
    pred=np.full((n,3,p),np.nan);bases=np.full((n,p),np.nan)
    tables=[];null=np.zeros((2,8))
    def corr(tb,pair):
        vals=tb[0].get(pair[0],null)+tb[1].get(pair[1],null)
        return vals[:,:7]/(8.+vals[:,7:])
    def choose(opts,t,layer):
        return opts[sel[t,layer],np.arange(p)]
    for t,first in enumerate(mo[:limit]):
        tables.append([])
        tr=np.where((k+15<=first)&np.isfinite(y).all(1))[0]
        va=tr[np.isfinite(pred[tr,0,0])]
        nobs[t]=(len(tr),len(va),k[tr[-1]]+10 if len(tr) else -1)
        if len(tr)<12:continue
        for l in range(3):
            j=va[-48:]
            if len(j)>=8:
                mse=((forecasts[l][j]-y[j,None,:])**2).mean(0)
                assert np.isfinite(mse).all()
                sel[t,l]=mse.argmin(0)
        X=x[tr];Y=y[tr]
        B=np.zeros((4,x.shape[1],7));B[0,0]=Y.mean(0)
        for i,r in enumerate([10.,100.,30.],1):
            W=np.ones(len(tr)) if i<3 else np.exp2((k[tr]-first)/126.)
            H=X.T*W
            B[i]=np.linalg.solve(H@X+np.diag([0.]+[r]*(X.shape[1]-1)),H@Y)
        coef[t]=B.transpose(0,2,1)[sel[t,0],np.arange(7)].T
        for l,pairs in enumerate([ids,fam[ids]]):
            tab=({},{});tables[-1].append(tab)
            error=y[va]-pred[va,l]
            data=np.column_stack((error,np.ones(len(va))))
            weighted=np.stack([data,data*np.exp2((k[va,None]-first)/126.)],axis=1)
            for i,j in enumerate(va):
                for side,code in enumerate(pairs[j]):
                    if code<0:continue
                    if code not in tab[side]:tab[side][code]=null.copy()
                    tab[side][code]+=weighted[i]
        for j in np.flatnonzero(month==t):
            forecasts[0][j]=x[j]@B
            bases[j]=forecasts[0][j,0]
            pred[j,0]=choose(forecasts[0][j],t,0)
            for l,pair in enumerate([ids[j],fam[ids[j]]],1):
                forecasts[l][j]=pred[j,l-1]
                forecasts[l][j,1:]+=corr(tables[t][l-1],pair)
                pred[j,l]=choose(forecasts[l][j],t,l)
    def predict(t,xx,a,b):
        assert nobs[t,0]>=12
        G=xx@coef[t];I=G.copy()
        for l,pair in enumerate([(a,b),(fam[a],fam[b])],1):
            mat=np.vstack([np.zeros(p),corr(tables[t][l-1],pair)])
            if l==1:I+=choose(mat,t,l)
            else:F=I+choose(mat,t,l)
        return np.stack((G,I,F))
    return dict(count=nobs,coef=coef,selection=sel,pred=pred,base=bases),predict

def politica(e,name,month,model,record=None):
    out,predict=model
    def callback(z):
        h,k,a,b=z[:4];t=month[h];d=0
        if out['count'][t,0]>=12:
            if name=='R':d=3
            else:
                G,I,F=predict(t,features(e,z),a,b)
                if name in 'AP':d=(0,1,3,5)[np.argmax([0.,*F[4:]])]
                else:d=3 if dict(D=G[0],C=G[2],I=I[2],F=F[2],W=F[5])[name]>0 else 0
        if record is not None:record.append((*z,d))
        return d
    return callback
