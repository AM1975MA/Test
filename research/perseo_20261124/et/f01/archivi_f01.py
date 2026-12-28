"""Registro mensile senza riempire assenze. Le righe di conto si raccordano a BP per singolo universo."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,hashlib,multiprocessing as mp
P=Path(__file__).resolve().parent
Q=P/'privato'
G=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
M=['TR','USA','EU']
U=[(g,m) for g in G for m in M]
def directory(i):return P.parent/f'W{i}/privato'
def parallel(fn,items):
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:return pool.map(fn,items,chunksize=1)
def save(tag,df):pd.DataFrame(df).to_csv(P/(tag+'.csv'),index=False,float_format='%.11g')
def prv(tag,df):pd.DataFrame(df).to_csv(Q/(tag+'.csv.gz'),index=False,float_format='%.13g',compression=dict(method='gzip',mtime=0))
def read(tag):return pd.read_csv(Q/(tag+'.csv.gz'))
def mon(v,mo):return v[:,mo[1:]]/v[:,mo[:-1]]-1.
def daily(v):
    r=v[:,1:]/v[:,:-1]-1
    return np.stack((100*((v[:,-1]/v[:,0])**(365.2425/(pd.Timestamp('2026-11-02')-pd.Timestamp('2020-01-02')).days)-1),100*(v/np.maximum.accumulate(v,1)-1).min(1),r.mean(1)*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean(1))),axis=1)
def series(job):
    g,m=job;file=f'{g}_{m}.npz'
    with np.load(directory(40)/('run_'+file)) as a:
        mo=a['mo'];dates=a['dates'];keep=a['keep'];bp=a['v'][0]
    with np.load(directory(31)/('seg_'+file)) as a:
        for k,r in zip(['mo','dates','keep'],[mo,dates,keep]):np.testing.assert_equal(a[k],r)
    if g=='FULL':assert keep.all()
    else:
        with np.load(directory(40)/('run_'+g[:2]+('B' if g[-1]=='A' else 'A')+'_'+m+'.npz')) as a:
            np.testing.assert_equal(keep,~a['keep'])
    nav=[];names=[];info=[];hashes=[];idx={}
    for code,src in sources.items():
        i=int(code[:2]);p=directory(i)
        def get(prefix,*keys):
            with np.load(p/(prefix+'_'+file)) as a:
                if 'dates' in a:np.testing.assert_equal(a['dates'],dates)
                if 'mo' in a:np.testing.assert_equal(a['mo'],mo)
                return [a[k] for k in keys]
        if code=='36C':
            v,lab,fix,ids=get('rami','v','metodi','fix','ind')
            lab=lab.tolist()+['F'+str(i) for i in ids];v=np.vstack([v,fix])
            x=None
        else:
            x=src[m,g];lab=x.metodo.tolist()
            if i==31:v=np.concatenate([get(t,'intero')[0][:,3] for t in ['test','b']])
            elif i in (32,33):v=np.concatenate([get(t,'v3')[0] for t in ['run','b']])
            elif code=='35B':
                with np.load(Q/('w35b_'+file)) as a:v=a['v']
            elif code=='36B':v=get('cal','v3')[0]
            elif i in (34,35,36):
                y,b=get('run','v3','r3');v=y[b]
            elif code=='40C':v=get('delay','v')[0][3::5]
            elif code=='39B':v=get('rami','v')[0][:4]
            else:
                y,n=get({'37B':'prot','39A':'pari','40B':'ext'}.get(code,'run'),'v','nomi')
                assert set(n.tolist())==set(lab)
                v=y[[n.tolist().index(k) for k in lab]]
            assert len(v)==len(lab),(code,v.shape,len(lab))
            check=daily(v)
            for k,name in enumerate(['CAGR','maxDD','Sortino']):
                if name in x:np.testing.assert_allclose(check[:,k],x[name].values,rtol=0,atol=2.e-8,err_msg=code)
        assert v.shape==(len(lab),len(dates)) and (v[:,0]==10000).all() and (v>0).all() and np.isfinite(v).all()
        if 'BP' in lab:np.testing.assert_equal(v[lab.index('BP')],bp)
        if len(code)==2:assert 'BP' in lab
        for tag,h in zip(lab,v):
            name='W'+code+'/'+tag
            uid=hashlib.sha256(h.tobytes()).hexdigest()
            hashes.append(uid);names.append(name)
            info.append([m,g,code,tag,idx.setdefault(uid,name),uid,int((h[mo[1:]]==h[mo[:-1]]).sum())])
        nav.append(v)
    a=np.concatenate(nav);ret=mon(a,mo)
    assert ret.shape==(len(names),82) and len(names)==len(set(names))
    np.savez_compressed(Q/('storia_'+file),v=a,ret=ret,nomi=names,mo=mo,dates=dates)
    return info
def init():
    global sources
    sources={}
    for i in range(31,41):
        files=sorted(directory(i).glob('universi*.csv.gz'))
        if i==39:files.append(directory(i)/'affiancato.csv.gz')
        for path in files:
            code=str(i)+('A' if path.name.startswith('affiancato') else path.name[8:-7])
            if code=='36C':sources[code]=None;continue
            a=pd.read_csv(path)
            if 'periodo' in a:a=a[a.periodo=='intero']
            a=a[a.scenario=='cap_rit']
            assert a.groupby(['area','gruppo']).size().nunique()==1
            sources[code]={k:v for k,v in a.groupby(['area','gruppo'])}
if __name__=='__main__':
    init();rows=parallel(series,U if not sys.argv[1:] else U[:3])
    df=pd.DataFrame(sum(rows,[]),columns='area gruppo archivio variante primo impronta mesi_piatti'.split())
    print(df.shape,df.groupby(['area','gruppo']).impronta.nunique().describe())
    if not sys.argv[1:]:
        prv('registro',df)
        z=df.groupby(['area','gruppo','archivio']).agg(varianti=('variante','size'),distinte=('impronta','nunique'),piatti=('mesi_piatti','sum')).reset_index()
        save('copertura',z)
        save('varianti',df.query("area=='TR' and gruppo=='FULL'")[['archivio','variante']])
