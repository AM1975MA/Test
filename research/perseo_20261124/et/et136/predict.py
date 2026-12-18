"""ET136. Calculate each order before admitting a matured label to the next quarterly fit."""
import sys,gzip,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
sys.path[:0]=['et135','et126']
from ranks import rd,many,write,KEY,M,base
from build import data,annual_key,plans
L=Path('et136/lock');O=Path('et136/out')
EX=['R','I','Q','P','T','B'];METHODS=EX+['U','A']
F=['et90','orig','lv','extreme','sign']
def credit(r,k):
    cut=np.sort(r)[-k];better=(r>cut)
    return better+(r==cut)*((k-better.sum())/(r==cut).sum())
def scale(v):return (5.5-v)/4.5
def ord10(x):
    return 1+np.argsort(np.argsort(-np.round(x,10),kind='stable'))
def digest(v):
    return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def load():
    a=base();f=many('forecast');y=many('outcome')
    ids=KEY+['ticker']
    assert f[ids].equals(y[ids]) and f.iloc[a.row][ids].reset_index(drop=True).equals(a[ids])
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(b)==f.ok.sum()
    f.loc[f.ok,['lv','N']]=b[:,[0,3]]
    a[['lv','N']]=f.iloc[a.row][['lv','N']].to_numpy()
    a['extreme']=a.p+a.down
    ch=rd('et130/lock/scelte.csv').query("layer=='L04'")
    assert len(ch)==174 and (ch['last'].fillna('')<ch.cut).all()
    a=a.merge(ch[KEY+['selected','cut']],on=KEY,validate='m:1')
    a['E']=np.select([a.selected.eq(k) for k in ['N','O','N0','O0','neutral']],[a.N,a.sign,.5*a.N+.25,.5*a.sign+.25,.5],default=np.nan)
    assert np.isfinite(a[['lv','extreme','E']]).all().all()
    clock=rd('et132/b/clock.csv').set_index(KEY)
    cal=plans().reset_index().sort_values('date')
    cal=cal[cal.date.ge('2022')].drop_duplicates(KEY)
    cal=cal[~cal.assign(month=cal.date.str[:7]).duplicated(['market','month'])].copy()
    nextdates=cal.groupby('market').date.shift(-1)
    cal['nextdate']=nextdates.fillna('')
    cal=cal.set_index(KEY)
    out={}
    for m in M:
        sg=a[a.market==m].groupby('date')
        for t,g in sg:
            d=clock.loc[m,t]
            assert d['prev']<t and d.known<t and annual_key(t)==d.cut==g.cut.iat[0]
            idx=g.row.to_numpy()
            rr=np.argsort(g.R.to_numpy())
            assert np.array_equal(g.R.to_numpy()[rr],np.arange(1,len(g)+1))
            h=g.iloc[rr[:10]]
            assert h.I.max()==10 and np.array_equal(h.I.to_numpy(),rankdata(h.ORIG))
            assert (g.loc[g.R>10,'I']==g.loc[g.R>10,'R']).all()
            x=(rankdata(np.c_[-h.ET90,-h.ORIG,h.lv,h.extreme,h.E],axis=0)-5.5)/4.5
            v=h.lv.to_numpy();p=h.extreme.to_numpy()
            near=(abs(v[:,None]-v)<=np.log1p(.05))&(abs(p[:,None]-p)<=.01)
            ii,jj=np.triu_indices(10,k=1)
            rec=dict(market=m,date=t,cut=d.cut,late=d.late,x=x,rows=h.row.to_numpy(),R=np.arange(1,11),
                     I=h.I.to_numpy(),near=near[ii,jj],i=ii,j=jj,tail=g.row.to_numpy()[rr[10:]])
            day=y.iloc[idx];assert day.complete.nunique()==1
            if day.complete.iat[0]:
                end=day.end.iat[0]
                assert day.end.nunique()==1 and end==cal.loc[(m,t),'nextdate'] and t<end
            else:
                end=''
                assert day.end.fillna('').eq(cal.loc[(m,t),'nextdate']).all()
            rec['end']=end
            out[m,t]=rec
    assert len(out)==174
    return out,f,y,a
def mature(out,f,y,a,m,keys):
    """Populate only dates allowed by the caller. Subsequent outcomes never enter a fit."""
    if not keys:return
    cache=mature.cache
    if m not in cache:
        bars=data(m);cache[m]=(pd.DatetimeIndex(bars['dates']),pd.Index(bars['names']),bars['open'],bars['volume'])
    dates,names,op,vol=cache[m]
    for t in keys:
        b=out[m,t];end=b['end']
        assert end and 'valid' not in b
        g=f[(f.market==m)&(f.date==t)]
        rows=g.index.to_numpy();idx=names.get_indexer(g.ticker);assert idx.min()>=0
        start,stop=dates.get_loc(t),dates.get_loc(end)
        o=op[[start,stop]][:,idx];v=vol[[start,stop]][:,idx]
        good=((o>0)&(v>0)&np.isfinite(o)&np.isfinite(v)).all(axis=0)
        ret=np.full(len(g),np.nan);ret[good]=o[1,good]/o[0,good]-1
        excess=ret-np.nanmedian(ret[g.rep.to_numpy()])
        for name,val in [('valid',good),('up',excess>=.05),('dn',excess<=-.05)]:
            np.testing.assert_array_equal(y.iloc[rows][name].to_numpy(),val)
        z=g.index.get_indexer(b['rows']);assert z.min()>=0
        b['valid']=bool(good[z].all())
        if b['valid']:
            r=ret[z];rank=rankdata(-r);b['rank']=rank;b['target']=scale(rank)
            b['top']=credit(r,2);b['first']=credit(r,1)
            assert np.isclose(b['top'].sum(),2) and np.isclose(b['first'].sum(),1)
            b['comp']=np.sign(r[b['i']]-r[b['j']])
mature.cache={}
def fit(past,name):
    Xs=[];ys=[];last='';count=0
    for b in past:
        x=b['x']
        if name=='P':
            s=b['near']&(b['comp']!=0)
            if not s.any():continue
            x=x[b['i'][s]]-x[b['j'][s]];y=b['comp'][s]
        elif name=='Q':y=b['target']
        else:y=b['top']-.2
        Xs.append(x.T@x/len(x));ys.append(x.T@y/len(x))
        last=max(last,b['end']);count+=len(x)
    w=np.zeros(5)
    if len(ys)>=6:w=np.linalg.solve(np.mean(Xs,axis=0)+.1*np.eye(5),np.mean(ys,axis=0))
    return w,len(ys),last,count
def run():
    out,f,y,a=load();fits=[];ws=[];frames=[];log=[]
    for q in sorted({b['cut'] for b in out.values()}):
        hist={};beta={}
        for m in M:
            ready=[t for (market,t),b in out.items() if market==m and b['end'] and b['end']<q]
            assert all('pred' in out[m,t] for t in ready)
            mature(out,f,y,a,m,[t for t in ready if 'valid' not in out[m,t]])
            hist[m]=[out[m,t] for t in sorted(ready) if out[m,t]['valid']]
            beta[m]={k:fit(hist[m],k) for k in ['Q','P','T']}
        for m in M:
            past=hist[m];co=beta[m];others=[beta[j]['Q'] for j in M if j!=m]
            x,n,last,count=co['Q']
            transfer=min([n]+[z[1] for z in others])>=6
            co['B']=(.5*x+.5*np.mean([z[0] for z in others],axis=0),n,max([last]+[z[2] for z in others]),count) if transfer else co['Q']
            for name,(w,months,end,obs) in co.items():
                assert end<q
                fits.append(dict(market=m,cut=q,model=name,months=months,last=end,obs=obs,transfer=name=='B' and transfer,**dict(zip(F,w))))
            loss=np.zeros(len(EX))
            for b in past:
                assert b['end']<q and b['cut']<q
                loss=.9*loss+np.mean((b['pred']-b['target'][:,None])**2,axis=0)
            w=np.exp(-loss)
            w=.5*w/w.sum()+.5/len(EX) if n>=6 else np.ones(len(EX))/len(EX)
            assert np.isclose(w.sum(),1) and w.min()>=.5/len(EX)-1.e-12
            ws.append(dict(market=m,cut=q,months=n,last=last,**dict(zip(EX,w)),**{'err_'+k:v for k,v in zip(EX,loss)}))
            for (market,t),b in out.items():
                if market!=m or b['cut']!=q:continue
                assert 'valid' not in b and 'pred' not in b
                scores=dict(row=b['rows'],R=b['R'],I=b['I'])
                for k,(v,months,_,_) in co.items():scores[k]=ord10(b['x']@v) if months>=6 else b['R']
                pred=scale(np.column_stack([scores[k] for k in EX]))
                b['pred']=pred
                scores.update(U=ord10(pred.mean(1)),A=ord10(pred@w))
                for k in METHODS:
                    assert np.array_equal(np.sort(scores[k]),b['R'])
                    assert len(set(b['rows']).intersection(b['tail']))==0
                frames.append(pd.DataFrame(scores))
                log.append(dict(market=m,date=t,cut=q,late=b['late'],tail=digest(b['tail'].astype('<i4')),
                        features=digest(b['x'].astype('<f8')),orders=digest(np.array(list(scores.values()),dtype='<i4'))))
    v=pd.concat(frames).sort_values('row')
    assert len(log)==174 and len(fits)==240 and len(ws)==60 and len(v)==1740 and v.row.is_unique
    assert np.array_equal(v.row,a.loc[a.R<=10,'row'])
    write(fits,L/'fit.csv');write(ws,L/'weights.csv');write(log,L/'clock.csv')
    (L/'orders.csv.gz').write_bytes(gzip.compress(v.to_csv(index=False).encode(),mtime=0))
    print(len(v),len(fits),len(ws))
if __name__=='__main__':run()
