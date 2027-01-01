from core import *
import multiprocessing as mp,time,os,json
CHOICES=['F','M','U','R','R2','F2','M2']
def run_group(task):
    family,h,phase,sc=task
    label=f'{family}_{h}_{sc}_{phase:02d}'
    z=signals[family,h]
    algos=CHOICES+([] if family!='X7' else list('ABCD'))
    if family=='X7' and h==5 and phase==0:algos+=['Z','I150']
    d={};rows=[];lag=tc.S[sc][0]
    for k in algos:
        if k in ['Z','I150']:a=ids;flag=np.ones(len(a),bool)
        else:a,flag=plan(z,ids,w,h,phase,k)
        effective=flag&(q['Z'][:,0]>0)
        changed=(np.any((ids!=a)&(w>0),1))&effective
        y,o,logs,c=run(a,sc,'I150' if k=='I150' else 'Z',0,cap)
        err,mc,book=tc.audit(e,o,0,y,sc,cap)
        assert err<1.e-6 and mc>=-1.e-6
        if k in ['Z','I150']:
            with np.load(f'p09/{m}_conti.npz') as bb:
                np.testing.assert_array_equal(y,bb['2020_'+sc+'_'+k])
        d[k+'_v']=y/fx;d[k+'_o']=o
        d[k+'_on']=np.concatenate((np.zeros(lag,bool),effective[:-lag]))
        d[k+'_diff']=np.concatenate((np.zeros(lag,bool),changed[:-lag]))
        d[k+'_ids']=a.astype('int16')
        if phase==0:
            d[k+'_registro']=book
        rows.append(dict(area=m,gruppo=family,H=h,fase=phase,scenario=sc,metodo=k,
            costo_eur=(o['fee']/fx[o['day']]).sum(),ordini=len(o),stop=o['stop'].sum(),incompleti_vendita=logs[1],
            mancati_acquisti=logs[7],in_coda=logs[5],max_linee=logs[6],errore=err,cassa_min=mc,
            impronta=hashlib.sha256(y.tobytes()+o.tobytes()).hexdigest()))
    np.savez_compressed(P/f'{m}_{label}.npz',**d)
    return rows
if __name__=='__main__':
    tic=time.time()
    extra=sys.argv[1:]==['EU']
    for m in (['EU'] if extra else ['USA','TR','EU']):
        out=[]
        e,dt,ix,names,ids,w,q,run=tc.markets(m)
        fx=tc.rates(m,dt);cap=round(10000*fx[0],2)
        signals={('X7',h):pd.read_parquet(P/f'seg_{m}_{h}.parquet') for h in [5,21]}
        if m=='TR':
            for h in [5,21]:signals['X8T',h]=pd.read_parquet(P/'seg_T.parquet')
        if extra:signals={('X8EU',h):pd.read_parquet(P/'seg_TE.parquet') for h in [5,21]}
        tasks=[(f,h,t,s) for s in tc.S for f,h in signals for t in range(h)]
        with mp.get_context('fork').Pool(int(os.getenv('X8_WORKERS','5'))) as pool:
            for i,rec in enumerate(pool.imap(run_group,tasks)):
                out+=rec
                if i%26==25:print(m,i+1,'/',len(tasks),'elapsed',round(time.time()-tic),flush=True)
        pd.DataFrame(out).to_csv(P/('ledger_EU_extra.csv' if extra else f'ledger_{m}.csv'),index=False,float_format='%.14g')
        print(m,len(out),'conti',flush=True)
        del e,run
