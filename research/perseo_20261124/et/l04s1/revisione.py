"""Audit indipendente L04S1. Avviare dalla cartella che contiene prova.
python -B prova/revisione.py
Usa i file originari e i risultati in sola lettura. Non eseguire con python -O.
Le date sono indici di seduta dello specifico mercato.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
os.environ.setdefault('PERSEO_Q','raw/ETF/Perseo_Q_Ricerca_20261213.zip')
import sys, hashlib, glob
from pathlib import Path
import pandas as pd
import numpy as np
import forecast as F

HERE=Path(__file__).parent
if 'all' not in sys.argv:
    sys.argv.append('all')  # tutti gli idonei in data.py
import data
CUTS=[('USA',24,0), ('EU',36,7), ('TR',57,11)]
H=(5,10,20)

def verify_inputs():
    for line in (HERE/'pred.sha256').read_text().splitlines():
        sha,p=line.split()
        with open(p,'rb') as src:
            assert hashlib.file_digest(src,'sha256').hexdigest()==sha
    f=pd.concat(pd.read_csv(p,usecols=['ok','market','date','ticker','family_id','f7'])
                for p in sorted(glob.glob('et119/out/forecast*.gz')))
    for m,_,_ in CUTS:
        t=pd.read_csv('run/train_'+m+'.csv').query("k==20")
        base=np.load('run/'+m+'20.npy',mmap_mode='r')
        mapping={};fam={};ranges=[];f7=0
        for j,date,N,L in t[['j','date','N','L']].itertuples(index=False,name=None):
            one=f.loc[(f.market==m)&(f.date==date)&f.ok].sort_values('ticker')
            assert len(one)==N
            ranges.append(one.family_id.nunique())
            f7+=one.f7.sum()
            idx=np.searchsorted(base[:,0],j)
            ids=base[idx:idx+L*N,2].reshape(L,N)
            assert len(np.unique(ids[0]))==N and (ids==ids[0]).all()
            for i,ticker,fm in zip(ids[0],one.ticker,one.family_id):
                assert mapping.get(i,ticker)==ticker and fam.get(i,fm)==fm
                mapping[i]=ticker;fam[i]=fm
        assert len(mapping)==len(set(mapping.values()))
        assert f7==110 and len(t)==55
        print(m,'ticker',len(mapping),'famiglie per piano',min(ranges),max(ranges),'F7',f7,flush=True)
        for k in H:
            x=np.load('run/'+m+str(k)+'.npy',mmap_mode='r')
            y=np.load('et172/'+m+str(k)+'.npy',mmap_mode='r')
            assert np.array_equal(x[np.searchsorted(x[:,0],24):],y,equal_nan=True)
            assert np.all(x[:,:5]==base[:,:5])
            assert np.isfinite(x[:,[4,9,10,11,12,14,16]]).all()
            z=pd.read_csv('run/train_'+m+'.csv').query('k==@k').reset_index(drop=True)
            J=x[:,0].astype(int);D=x[:,1].astype(int)
            assert np.all(np.diff(D)>=0) and np.all(np.diff(D)<=1)
            assert np.all(np.diff(J)>=0) and np.all(np.diff(J)<=1)
            b=np.flatnonzero(np.r_[True,np.diff(J)>0])
            assert np.array_equal(np.bincount(J)[3:],z.N*z.L)
            known=np.searchsorted(D[b],D+k-1,side='right')
            increases=np.bincount(known[np.isfinite(x[:,8])],minlength=len(b)+1)
            assert np.array_equal(increases[2:len(b)],z.trainETF.diff()[2:])
            print(m,k,'replica matrici esatta, incrementi training verificati',len(b)-2,flush=True)

def first_stage():
    # Riesegue il codice ET172 fino al piano richiesto. Le uniche modifiche
    # strumentali sono rimuovere le scritture, limitare i piani e censurare
    # prezzi e volumi dal giorno di apertura incluso. Gruppi e famiglie fissi.
    src=(HERE/'replica.py').read_text().split('   logs.append')[0]
    assert ' r=np.diff(np.log(c)' in src and '  p=np.load' in src
    src=src.replace(' r=np.diff(np.log(c)', ''' end=int(np.load(f'et165/{m}{selected}.npz')['first'])+delta
 c[end:]=np.nan;o[end:]=np.nan;v[end:]=0
 r=np.diff(np.log(c)''')
    src=src.replace('  p=np.load','  if j>selected:break\n  p=np.load')
    src+="""
   if j==selected:
    base=np.load(f'et172/{m}{k}.npy',mmap_mode='r')
    start=np.searchsorted(base[:,1],end)
    assert base[start,1]==end and base[start+len(ids)-1,1]==end
    original=np.array(base[start:start+len(ids),9:13])
    pred=np.stack([x[delta] for x in out],axis=-1)
    assert np.array_equal(pred,original)
    print('primo stadio',m,j,dates[end].date(),k,pred.size,'scarto',np.max(abs(pred-original)),flush=True)
"""
    env={'__name__':'audit'}
    exec(src,env)
    for m,selected,delta in CUTS:
        env.update(selected=selected,delta=delta)
        env['run'](m)

def second_stage():
    for m,plan,offset in CUTS:
        base=np.load(f'run/{m}5.npy',mmap_mode='r')
        family,keep,first,f7=F.metadata(m,base)
        scope=base[:,0]>=24
        meta=np.load(f'final/meta{m}.npz')
        for key,z in [('family',family),('first',first),('f7',f7)]:
            assert np.array_equal(meta[key],z[scope])
        assert f7[scope&first].sum()==68
        d=base[:,1].astype(int)
        assert np.all(np.bincount(d[keep])[d.min():]==np.minimum(80,
            np.bincount(d[np.unique(d*100000+family,return_index=True)[1]])[d.min():]))
        assert np.unique(d[keep]*100000+family[keep]).size==keep.sum()
        for k in H:
            a=np.load(f'run/{m}{k}.npy',mmap_mode='r')
            ref=np.load(f'final/pred{m}{k}.npy',mmap_mode='r')
            assert ref.shape==(scope.sum(),11)
            assert np.all((ref>=0)&(ref<=1))
            rows=np.flatnonzero(keep & np.isfinite(a[:,8]))
            exits=d[rows]+k-1
            log=pd.read_csv(f'final/log{m}{k}.csv')
            assert np.array_equal(log.plan,np.arange(24,58))
            starts=np.searchsorted(a[:,0],log.plan)
            assert np.array_equal(log.cutoff,d[starts])
            n=np.searchsorted(exits,d[starts],side='left')
            assert np.array_equal(log.ntrain,n)
            assert np.array_equal(log.max_exit,exits[n-1])
            assert np.all(log.max_exit<log.cutoff)
            assert np.array_equal(log.ntest,np.diff(np.r_[starts,len(a)]))
            # Reconstruire solo dal prefisso prima della prima apertura del piano.
            # L'ultimo ETF-giorno di training ha indice <= cutoff−k.
            j0=int(np.searchsorted(a[:,0],plan))
            cutoff=d[j0]; target=cutoff+offset
            stop=np.searchsorted(d,cutoff-k,side='right')
            train=np.array(a[:stop][keep[:stop]])
            train=train[np.isfinite(train[:,8])]
            assert len(train)==n[plan-24]
            testing=np.array(a[d==target])
            assert np.all(testing[:,0]==plan)
            # Le sole colonne ammesse come input sono sigma e R, G, M previsti.
            def design(x):
                sigma=np.minimum(.2,np.maximum(1e-5,x[:,4]))
                return np.clip(np.c_[x[:,11]/sigma/k**.5,x[:,10]/sigma/k**.5,
                                      x[:,9]/sigma/k**.5,np.log(sigma)],-10,10)
            testing[:,[5,6,7,8,13,15]]=np.nan
            days=train[:,1].astype(int)
            _,iv,ct=np.unique(days,return_inverse=True,return_counts=True)
            pred=F.fit(design(train),np.expm1(train[:,8]),1./ct[iv],design(testing),days)
            original=ref[d[scope]==target]
            err=np.max(abs(pred.astype('float32')-original))
            assert err<1e-6
            print('secondo stadio',m,plan,offset,k,pred.size,'scarto',err,flush=True)

if __name__=='__main__':
    verify_inputs()
    first_stage()
    second_stage()
