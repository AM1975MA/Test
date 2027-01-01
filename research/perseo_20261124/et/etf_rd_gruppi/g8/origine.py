"""G8A. Ricostruzione delle proposte storiche partendo dai piani F04 e dai prezzi F29."""
import sys,ctypes as ct,ast,subprocess
from types import SimpleNamespace as NS
sys.path.insert(0,'g7')
from conti7 import *
R=Path('g8priv');V=Path('g8')
def save(rows,name,private=False):
    df=pd.DataFrame(rows);df.to_csv((R if private else V)/(name+'.csv'),index=False,float_format='%.12g');return df
def functions(path,names):
    d={'np':np,'pd':pd,'NS':NS,'M':['USA','EU','TR']}
    s=(R/path).read_text()
    for a in ast.parse(s).body:
        if isinstance(a,ast.FunctionDef) and a.name in names.split():exec(ast.get_source_segment(s,a),d)
    return d
def build():
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g8priv/et182/trail.cpp -o g8priv/trail.so'.split(),check=True)
    f=ct.CDLL(str((R/'trail.so').resolve())).targets
    f.argtypes=[ct.c_int]*5+[ct.c_void_p]*10+[ct.c_int]*4+[ct.c_void_p]*2;f.restype=None
    return f
def past(m,days,cut):
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        i=pd.DatetimeIndex(raw['dates']).get_indexer(days[:cut]);assert min(i)>=0 and (np.diff(i)==1).all()
        c=pd.DataFrame(raw['close'][:i[-1]+1]).ffill().fillna(1.).to_numpy()[i];ok=np.isfinite(raw['low'][i])
        q=dict(C=np.ascontiguousarray(np.pad(c,((0,0),(0,2)),constant_values=1.)),low_observed=np.ascontiguousarray(np.pad(ok,((0,0),(0,2)),constant_values=True)))
    functions('et182/prices.py','trail')['trail'](q)
    return {k:np.ascontiguousarray(a) for k,a in q.items()}
def reconstruction(m,g,q,ix,days,model,cut):
    n=cut;N=q['C'].shape[1]-2;start=days.searchsorted(np.datetime64('2022-01-03'));ix=ix[ix<n]
    z=NS(m=m,n=n,cash=N,q=q,ix=ix,start=start,test=ix>=start,empty=np.zeros(len(ix),'u1'))
    a=R/'fonti/ETF/Perseo_F04.zip'
    with grab(a,f'tmp04/variante/{g}/{m}_B.npz') as obj:p=dict(obj)
    with grab(a,f'tmp04/variante/{g}/s11.npz') as obj:pred=obj['I']
    first=int(p['I'][0]);h=functions('et182/model.py','path signal')
    h['market']=lambda area:z;h['choices']=lambda area,typ:(p[typ][:,:len(ix)],p[typ+'_mode'][:,:n])
    row=ix.searchsorted(np.arange(n),'right')-1;assert row.min()>=0
    seq=[];raw=[]
    for typ,code,trail in [('D','0000',1),('D','0013',2),('D','0414',2),('NO_CLUSTER','0344',2)]:
        t=h['path'](m,0,typ);special=typ!='D'
        if special:
            sub=pred[pred[:,11]==h['M'].index(m)][:z.test.sum()]
            flip=h['signal'](t,sub,'C')
        else:flip=z.empty
        vec=[ix,t.ids,t.info,q['C'],q['low_observed'],q['width'],q['recover'],np.array(list(map(int,code)),np.int32),flip,np.ones(len(ix))]
        assert all(v.flags.c_contiguous for v in vec) and all(v.dtype==np.dtype(b) for v,b in zip(vec,['i8','i8','f8','f8','?','f8','?','i4','u1','f8']))
        ids=np.empty((n,2),'i8');w=np.empty((n,2))
        model(n,N+2,start,int(ix[ix>=start][0]),len(ix),*[v.ctypes.data for v in vec],trail,0,1,1,ids.ctypes.data,w.ctypes.data)
        seq.append((ids,w,t.mode));raw.append(p[typ][0,row,:2].astype(int))
    lib=[np.stack(v) for v in zip(*seq)];raw=np.stack(raw,axis=1)
    alpha=functions('w29_prepara.py','distinct')['distinct'](raw)
    vote=functions('w20_motore.py','finalvote')['finalvote'](lib,alpha,N,((lib[2].sum(0)>2).astype('u1'),np.ones(n,bool),np.ones(n),np.ones(n,bool)))
    base=functions('w20_separa.py','layers')['layers'](vote,1,0,True)
    y=functions('w28_strategie.py','banda')['banda'](base,0)
    return dict(ids=y[0],w=y[1],mode=y[2],raw=raw,alpha=alpha,subid=lib[0].transpose(1,0,2),subw=lib[1].transpose(1,0,2),prima=base[1]),first
def run():
    model=build();rows=[];evidence=[];t0=time.time();tab=pd.read_csv(R/'et12/dati/piani.csv')
    for m in AREAS:
        e=area(m);days=e['days'];n=len(days);q=past(m,days,n)
        t=tab[(tab.market==m)&(tab.date<'2026-11-02')];ix=pd.DatetimeIndex(days).get_indexer(pd.to_datetime(t.date));assert (ix>=0).all()
        for g in G:
            mat,first=reconstruction(m,g,q,ix,days,model,n);ids,w,_=read(m,g)['H']
            ok=((mat['ids']==ids)|((mat['w']==0)&(w==0))).all(1)&np.isclose(mat['w'],w,rtol=0,atol=1.e-12).all(1)
            assert ok.all(),(m,g,first,np.where(~ok)[0][:10],(~ok).sum())
            mode=e['prev'][g+'_mode'];assert np.array_equal(mat['mode'][first:],mode[first:])
            if g=='FULL':
                for months in [36,48,72]:
                    k=e['mo'][months];partial,_=reconstruction(m,g,past(m,days,k),ix,days,model,k)
                    for key,v in mat.items():np.testing.assert_array_equal(partial[key],v[:k],err_msg=key)
            raw=mat['raw'];same=(np.sort(raw[:,0],1)==np.sort(raw[:,3],1)).all(1)
            active=(w.sum(1)>0);alt=(np.max(abs(w-mat['prima']),axis=1)>1.e-10)
            before=(pd.to_datetime(t.known)<pd.to_datetime(t.date)).sum()
            rows.append(dict(area=m,gruppo=g,sedute=n,formazioni=len(ix),note_prima=before,accordo=same[ix].sum(),distinte=(~same[ix]).sum(),attive=active.sum(),banda=alt.sum(),mancate=(~ok).sum(),mode_iniziale_ereditato=first,scarto_peso=abs(w-mat['w']).max()))
            np.savez_compressed(R/f'{m}_{g}_H.npz',**mat,ix=ix)
            if g=='FULL':print(rows[-1],flush=True)
        print(m,round(time.time()-t0,1),flush=True)
    a=save(rows,'origini_tutte',True);save(a[a.gruppo=='FULL'],'origine')
    save(a[a.gruppo!='FULL'].groupby('area',as_index=False)[['sedute','formazioni','accordo','distinte','banda','mancate']].sum(),'origine_meta')
if __name__=='__main__':run()
