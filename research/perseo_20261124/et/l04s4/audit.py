"""L04S4, verifica indipendente. Dalla radice di replica:
python -B s4/audit.py
python -B s4/audit.py --score > s4/audit.txt
La modalità predefinita verifica i segnali senza leggere gli esiti.
"""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
import sys,hashlib
from pathlib import Path
import numpy as np
import pandas as pd

def check(manifest,subset=None):
    rows=dict(tuple(line.split()[::-1]) for line in Path(manifest).read_text().splitlines())
    for file in (subset if subset is not None else rows):
        with open(file,'rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()==rows[file],file

def signals(m):
    base=dict(np.load(f'priv2/{m}.npz'))
    old=dict(np.load(f'priv3/pred{m}.npz'))
    new=dict(np.load(f'priv4/{m}.npz'))
    check('s3/locked.sha256',[f's3/time{m}.csv'])
    time=pd.read_csv(f's3/time{m}.csv').set_index('j')
    log=pd.read_csv(f's3/log{m}.csv').set_index('j')
    x=pd.DataFrame(base['X'],columns=base['fields'])
    assert not x.duplicated(['month','id']).any()
    assert np.array_equal(old['mgr'][:,2],x.R) and (x.vol>0).all()
    assert np.array_equal(time.index,np.arange(3,58)) and np.array_equal(log.index,np.arange(24,58))
    assert np.array_equal(time['first']-1,time.last_feature)
    assert np.array_equal(np.diff(time['first']),time.days.values[:-1])
    assert np.array_equal(time.loc[24:,'first'],log.cutoff)
    assert np.array_equal(time.loc[24:,'date'],base['dates']) and np.array_equal(log.date,base['dates'])
    assert np.array_equal(pd.to_datetime(base['dates']).to_period('M'),pd.period_range('2024-01',periods=34,freq='M'))
    assert np.all(log.last_exit<log.cutoff)
    first=(time.n*time.days).cumsum().shift(1,fill_value=0)
    # Nuovo calcolo sul solo catalogo del mese corrente. Per ogni ETF si
    # rilegge all'indietro lo storico contiguo finché termina la zona neutra.
    computed=np.empty((len(x),3))
    order=list(new['labels'])
    calls=np.empty((len(x),len(order)),dtype='int8')
    assert set(order)==set('S R B H10 H20 H30 C B20 S20 R20'.split()) and len(order)==10
    history={}
    for month in range(34):
        j=month+24
        rows=np.flatnonzero(x.month==month)
        assert len(rows)==time.at[j,'n']==log.at[j,'n']
        ix=np.arange(first.at[j],first.at[j]+len(rows))
        assert np.array_equal(ix,old['idx'][rows])
        assert np.array_equal(ix-first.at[24],x['index'].to_numpy()[rows])
        q0=old['pq'][rows,0,0,1]
        assert np.all(np.abs(q0-log.at[j,'q0'])<1e-14)
        s=old['pq'][rows,0,2,1]-q0
        r=x.R.to_numpy()[rows]/(x.vol.to_numpy()[rows]*np.sqrt(20))
        def scale(u):
            rank=pd.Series(np.abs(u)).rank(method='average').to_numpy()
            return (np.sign(u)*(2*rank-1)).astype(int)
        ss,rr=scale(s),scale(r)
        S=ss/(2*len(rows))
        R=rr/(2*len(rows))
        B=(ss+rr)/(4*len(rows))
        computed[rows]=np.c_[S,R,B]
        for i,a,b,c in zip(rows,S,R,B):
            key=base['names'][int(x.at[i,'id'])]
            seq=history.setdefault(key,[])
            if seq and seq[-1][0]!=month-1:seq.clear()
            seq.append((month,a,b,c))
            def direct(v):return 1 if v>=0 else -1
            def maintain(k,h):
                for record in reversed(seq[1:]):
                    if abs(record[k])>h:return direct(record[k])
                return direct(seq[0][k])
            def consensus():
                for _,v,w,_ in reversed(seq[1:]):
                    if direct(v)==direct(w):return direct(v)
                return direct(seq[0][3])
            values=dict(S=direct(a),R=direct(b),B=direct(c),C=consensus(),
                        B20=0 if abs(c)<=.20 else direct(c),
                        S20=maintain(1,.20),R20=maintain(2,.20))
            for h in (10,20,30):values['H'+str(h)]=maintain(3,h/100.)
            calls[i]=[values[name] for name in order]
    # Autogiunzione per codice e data esattamente un mese prima.
    pairs=pd.MultiIndex.from_frame(x[['id','month']])
    prev=pairs.get_indexer(pd.MultiIndex.from_arrays([x.id,x.month-1]))
    np.testing.assert_array_equal(new['prev'],prev)
    np.testing.assert_array_equal(new['day'],log.cutoff.to_numpy()[x.month.astype(int)])
    np.testing.assert_array_equal(new['keys'],x[['id','month']].to_numpy())
    assert np.isfinite(computed).all()
    np.testing.assert_array_equal(new['score'],computed)
    np.testing.assert_array_equal(new['calls'],calls)
    print(m,'tagli verificati',len(log),'rinnovi ETF',len(x),'punteggi identici',computed.size,
          'decisioni identiche',calls.size,flush=True)
    return base,log,pd.DataFrame(calls,columns=order)

def ratio(x,y):
    with np.errstate(divide='ignore',invalid='ignore'):
        return np.divide(x,y)*100

def metric(z):
    # F, BA, T in percentuale
    return np.stack([ratio(z[...,4],z[...,5]),
                     (ratio(z[...,0],z[...,1])+ratio(z[...,2],z[...,3]))/2,
                     ratio(z[...,6],z[...,7])],axis=-1)

def fmt(x):return ' '.join(f'{v:.8f}' for v in x)

def test(tables,years):
    z=np.stack([tables[name] for name in ['H20','S','B']],axis=1)
    def contrast(t):
        values=metric(t)
        return (values[...,:1,:]-values[...,1:,:]).reshape(*t.shape[:-2],6)
    print('TR A2_dec H20-S [F BA T] H20-B [F BA T] in punti')
    print('Stime',fmt(contrast(z.sum(0))))
    for yr in [2024,2025,2026]:
        ok=years!=yr
        # Le coppie collegate all'anno escluso vengono rimosse a entrambi i lati.
        t=np.column_stack([z[ok,:,:4].sum(0),z[ok&np.r_[False,ok[:-1]],:,4:].sum(0)])
        print('Escluso',yr,fmt(contrast(t)))
    rng=np.random.default_rng(17208)
    for length in (3,6):
        starts=rng.integers(34,size=(10000,(34+length-1)//length))
        w=np.zeros((10000,34))
        for i in range(34):
            w[np.arange(10000),(starts[:,i//length]+i%length)%34]+=1
        zrep=(w@z.reshape(34,-1)).reshape(10000,3,-1)
        vals=contrast(zrep)
        print('Blocco',length,'non validi',*(~np.isfinite(vals)).sum(axis=0))
        for k,b in zip(['inferiore','superiore'],np.nanpercentile(vals,[2.5/6,100-2.5/6],axis=0)):
            print('Blocco',length,k,fmt(b))

def evaluate(m,base,log,calls):
    f=f'priv3/y{m}.npy'
    check('s3/results.sha256',[f])
    y=np.load(f)
    near=(y>=.03)|(y<=-.03)
    allnz=np.isfinite(y)&(y!=0)
    positive=y>0
    x=base['X']
    month=x[:,-1].astype(int)
    family=x[:,2].astype(int)
    day=log.cutoff.to_numpy()[month]
    year=pd.to_datetime(base['dates']).year.to_numpy()
    # Matrice codice × mese con righe mancanti esplicite, senza riporto.
    loc=np.full((len(base['names']),34),-1)
    loc[x[:,1].astype(int),month]=np.arange(len(x))
    i,j=loc[:,:-1].ravel(),loc[:,1:].ravel()
    valid=(i>=0)&(j>=0)
    i,j=i[valid],j[valid]
    assert np.array_equal(month[j],month[i]+1) and np.array_equal(x[i,1],x[j,1])
    independent=day[j]-day[i]>=20
    print(m,'coppie di mesi non sovrapposte',sum(np.diff(log.cutoff)>=20),'su 33')
    print(m,'gruppo modello estremi stabili falsi inversioni rilevate esatte opposte F BA T',
          'poi coppie/falsi/rilevate per finestre disgiunte e per tutti i non nulli')
    for g in ['A2_dec','cat','common','O_dec','O_10','F7']:
        active=(base['bits'][-1]&(1<<list(base['groups']).index(g)))!=0
        tables={}
        for name in calls:
            use=active&(calls[name].to_numpy()!=0)
            up=calls[name].to_numpy()>0
            keep=use&near
            # Medie successive per famiglia e poi data.
            mat=pd.DataFrame(np.column_stack([up&positive,positive,~up&~positive,~positive])[keep].astype(float))
            w=mat.groupby([month[keep],family[keep]]).mean().groupby(level=0).mean().reindex(range(34),fill_value=0)
            selected=use[i]&use[j]
            changed=up[i]!=up[j]
            reversal=positive[i]!=positive[j]
            both=selected&near[i]&near[j]
            correct=both&changed&reversal&(up[j]==positive[j])
            wrong=both&changed&reversal&(up[j]!=positive[j])
            assert np.array_equal(correct,both&(up[i]==positive[i])&(up[j]==positive[j])&reversal)
            events=np.column_stack([changed&~reversal,~reversal,changed&reversal,reversal])
            counts=pd.DataFrame(events[both].astype(int)).groupby(month[j[both]]).sum().reindex(range(34),fill_value=0)
            z=np.column_stack([w.values,counts.values])
            assert z[0,4:].sum()==0
            tables[name]=z
            fc,st,hit,inv=counts.sum().to_numpy()
            assert hit==correct.sum()+wrong.sum() and st+inv==both.sum()
            def tally(v):
                return [v.sum(),(v&changed&~reversal).sum(),(v&changed&reversal).sum()]
            print(m,g,name,keep.sum(),st,fc,inv,hit,correct.sum(),wrong.sum(),fmt(metric(z.sum(0))),
                  *tally(both&independent),*tally(selected&allnz[i]&allnz[j]))
        if m=='TR' and g=='A2_dec':test(tables,year)

def main():
    if not __debug__:raise SystemExit('Non usare python -O')
    check('s4/input.sha256')
    snapshots={m:signals(m) for m in ['TR','USA','EU']}
    if '--score' in sys.argv:
        check('s4/locked.sha256')
        for m,h in snapshots.items():evaluate(m,*h)

if __name__=='__main__':main()
