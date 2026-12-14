"""Eseguire da et23 con argomento la cartella contenente et18 e et20 privati."""
import hashlib,sys,os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
from assi import *
root=Path(sys.argv[1]).resolve();out=Path('dati');out.mkdir(exist_ok=True)
for line in Path('INPUT.sha256').read_text().splitlines():
    h,f=line.split();assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
assert Path('codice/assi.py').read_bytes()==(root/'et18/codice/assi.py').read_bytes()
def read(s):
    return pd.read_csv(root/f'et18/risultati/{s}.csv.gz',float_precision='round_trip',dtype={'h':str})
def save(d,f):
    d.to_csv(out/f,index=False,compression=dict(method='gzip',mtime=0) if f.endswith('.gz') else None)
K=['market','date','ticker']
states=read('stati_mensili')
es=read('esiti')
pr=read('previsioni')
assert (pr.latest<pr.cut).all() and (pr.cut<=pr.date).all()
hs=['5','10','21','M']
check=[];audit=[];shift=[];samples=[];panels=[]
for h in hs:
    w=es[es.h==h][K+['end','ret','valid']].merge(pr[pr.h==h][K+['Q']],on=K,how='left',validate='1:1')
    states=states.merge(w.rename(columns={k:k+h for k in ['end','ret','valid','Q']}),on=K,validate='1:1')
def div(a,b):
    return np.divide(a,b,out=np.full_like(a,np.nan),where=(b>0)&(a>0))-1
def slope(z):
    w=np.arange(-10.,11.)
    return (z*w).sum(axis=1)/770.
for m in ['USA','EU','TR']:
    with np.load(root/f'et20/dati/{m}.npz') as raw,np.load(root/f'et18/dati/{m}.npz') as src:
        days=pd.DatetimeIndex(src['dates']);nm=pd.Index(raw['names']);ix=pd.DatetimeIndex(raw['dates']).get_indexer(days);j=nm.get_indexer(src['names'])
        assert ix.min()>=0 and j.min()>=0 and np.all(np.diff(ix)==1)
        op,cl,vol,hi,lo=[raw[k][ix] for k in ('open','close','volume','high','low')]
        for v,k in zip([op,cl,vol],['open','close','volume']):np.testing.assert_equal(v[:,j],src[k])
    a=assi(cl,False);v,r,acc=a['N'][:3];o=stato(v,r,acc,0);oz=stato(v,r,acc)
    realop=np.where((op>0)&(vol>0),op,np.nan)
    ok=(lo>0)&(lo<=np.minimum(op,cl))&(hi>=np.maximum(op,cl))&(vol>0)&(lag(cl)>0)&np.isfinite(hi+cl+lo+vol+op)
    cs=np.vstack([np.zeros((1,len(nm)),int),np.cumsum(ok,axis=0)])
    def extract(i,k,j):
        s=i-1
        z=pd.DataFrame(dict(Oct=o[s,j],zone=oz[s,j],prev=o[s-3,j],V=v[s,j],R=r[s,j],A=acc[s,j],sigma=a['sig'][s,j]))
        # Controllo della memoria della finestra. Servono 26 o 21 chiusure complete.
        w=np.log(np.where(cl[s-25:i,j].T>0,cl[s-25:i,j].T,np.nan))
        past=slope(w[:,:21]);vn=slope(w[:,-21:]);vf=slope(np.column_stack([w[:,5:21],w[:,[20]].repeat(5,axis=1)]))
        z['net']=np.sign(vn-vf+past*0)
        z['flat5']=np.sign(slope(np.column_stack([w[:,-16:],w[:,[-1]].repeat(5,axis=1)]))+vn*0)
        z['real5']=np.nan
        if s+5<len(days):
            w2=cl[s-15:i+5,j].T
            z['real5']=np.sign(slope(np.log(np.where(w2>0,w2,np.nan)))+vn*0)
        for h in hs:
            e=k if h=='M' else i+int(h)
            z['ret'+h]=div(realop[e,j],realop[i,j]) if i<e<len(days) else np.nan
            if h in ['M','21']:z['late'+h]=div(realop[e,j],realop[i+1,j]) if i+1<e<len(days) else np.nan
        return z
    base=states[states.market==m].copy()
    for date,df in base.groupby('date'):
        df=df.reset_index(drop=True);i=days.get_loc(date);j=nm.get_indexer(df.ticker)
        assert j.min()>=0 and len(set(j))==len(j)
        end=df.endM.iloc[0];k=days.get_loc(end) if pd.notna(end) else -1
        assert df.endM.nunique(dropna=False)==1
        f=extract(i,k,j)
        assert np.array_equal(f.zone,df.oct)
        # Ricalcolo sul prefisso precedente alla data di ingresso
        prefix=assi(cl[:i,j],False)
        for n,key in enumerate('VRA'):
            np.testing.assert_allclose(f[key],df[key],atol=2e-8,rtol=1e-8)
            np.testing.assert_allclose(f[key],prefix['N'][n][-1],atol=2e-8,rtol=1e-8)
        assert np.array_equal(f.Oct,stato(*[val[-1] for val in prefix['N'][:3]],0))
        for h in hs:
            np.testing.assert_allclose(f['ret'+h],df['ret'+h],atol=1e-13,rtol=0.)
        check.append([m,date,days[i-1].strftime('%Y-%m-%d'),len(j),len(j)*4,df.slot.count(),np.nanmax(np.abs(f[['V','R','A']].values-df[['V','R','A']].values))])
        if date>='2026-11-01':continue
        samples.append(pd.concat([df.drop(columns=['V','R','A','J','oct']+['ret'+h for h in hs]),f],axis=1))
        if date<'2022':continue
        for offset in [0,-3,3]:
            t=i+offset
            mask=(cs[t]-cs[t-86]==86);mask[j]=False
            elig=mask&(o[t-1]>0)
            if offset==0:
                jj=np.flatnonzero(elig);z=extract(i,k,jj)
                z.insert(0,'line',jj);z.insert(0,'date',date);z.insert(0,'market',m)
                # Controlli esterni senza nomi o prezzi grezzi. Conservare solo gli assi necessari.
                panels.append(z.drop(columns=['R','A']))
                audit.append([m,date,len(nm),len(j),int(mask.sum()),len(jj),int((z.Oct==8).sum()),z.retM.count(),z.ret21.count()])
            # Le date spostate servono solo per la diagnosi e non riproducono una decisione T00
            for src,sel in [('esterni',np.flatnonzero(elig)),('titolari',j[df.slot.notna()])]:
                g=o[t-1,sel]
                if t+21>=len(days):continue
                ret=div(realop[t+21,sel],realop[t,sel])
                for grp,b in [('8',g==8),('567',(g>=5)&(g<=7))]:
                    b=b&np.isfinite(ret)
                    shift.append([m,date,days[t].strftime('%Y-%m-%d'),offset,src,grp,b.sum(),(ret[b]>0).sum(),np.sum(ret[b])])
    print(m,len(base),'verificato',flush=True)
save(pd.DataFrame(check,columns=['market','date','cut','states','returns','holders','max_error']),'verifica.csv')
save(pd.DataFrame(audit,columns=['market','date','universe','roster','history_external','eligible','o8','M','21']),'copertura.csv')
save(pd.DataFrame(shift,columns=['market','date','origin','offset','sample','group','n','wins','total']),'slittamenti.csv.gz')
save(pd.concat(samples,ignore_index=True),'piani.csv.gz')
# Quantizzazione dei soli dati di ricerca per l'archivio. I segni e gli stati sono già assegnati.
p=pd.concat(panels,ignore_index=True)
for col in ['V','sigma','ret5','ret10','ret21','retM','late21','lateM']:
    old=np.sign(p[col]);p[col]=p[col].round(10);assert np.array_equal(old,np.sign(p[col]),equal_nan=True)
for m,g in p.groupby('market'):
    save(g,f'esterni_{m}.csv.gz')
