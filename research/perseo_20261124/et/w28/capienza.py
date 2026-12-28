"""W28C. Limite per titolo e giorno, uscite pendenti e riscontro indipendente."""
from base import *
sys.path.insert(0,str(root/"W28"))
from vigilia import text
from math import floor
# Il calcolo dei segnali è esattamente quello W10, anche in presenza di code.
head=text[:text.index('        if reb and all(')].replace('    cash=10000.','''    cash=10000.
    pending={};urgent=set();partial=miss=delay=0;worst=0;queue=0
    actual=market_volume[m]''')
head=head.replace('if k>=deadline or any(', 'if j not in urgent and (k>=deadline or any(').replace('lag+3),k+1)):', 'lag+3),k+1))):')
tail="""
        used={}
        def fill(j,request):
            if not volume:return request
            if not obs[k,j]:return 0
            past=med[k,j]
            # Capienza nota al mattino. Il secondo limite simula la quantità eseguita.
            remaining=max(0,floor(volume*past)-used.get(j,0)) if past>0 else 0
            sent=min(abs(request),remaining)
            realized=actual[k,j]
            matched=max(0,floor(volume*realized)-used.get(j,0)) if realized>0 else 0
            return (1 if request>0 else -1)*min(sent,matched)
        new=reb and (volume or all(obs[k,j] for j in pos.keys()|{j for j in tar if f>0}))
        if new:
            union=sorted(tar.keys()|pos.keys())
            prev=cash+sum(num*pc[k,j] for j,num in pos.items())
            target={j:(floor(.95*prev*(tar.get(j,0.)*f)/pc[k,j]) if pc[k,j]>0 else 0) for j in union}
            pending.clear()
            for j in urgent:target[j]=0
            force=False
            last,last_f,last_cash=tar,f,plan_cash
        else:
            target=pending.copy()
        for j in sorted(target,key=lambda j:(target[j]>pos.get(j,0.),j)):
            old=pos.get(j,0.)
            wanted=target[j]-old
            delta=fill(j,wanted)
            if delta!=wanted:
                if wanted<0:
                    pending[j]=target[j];miss+=1
                else:partial+=1
            else:pending.pop(j,None)
            if delta==0:continue
            px=op[k,j]
            if j in urgent:px*=1.-slip/10000.
            fee=1.+abs(delta*px)*rate
            if delta>0 and delta*px+fee>cash+1.e-9:
                blocked+=1
                continue
            used[j]=used.get(j,0)+abs(delta)
            records.append((k,j,delta,px,fee,0))
            cash-=delta*px+fee
            assert cash>=-1.e-6
            if old+delta>0:pos[j]=old+delta
            else:
                pos.pop(j,None)
                if j in urgent:
                    urgent.remove(j);force=True
        for j in sorted(pos):
            if not obs[k,j] or j in urgent:continue
            ref=pc[k,j];barrier=ref*(1-dist[h,j])
            if not (op[k,j]<=barrier or 0<lo[k,j]<=barrier):continue
            raw=min(op[k,j],barrier)
            px=raw*(1-slip/10000.)
            num=fill(j,pos[j])
            if num>0:
                fee=1.+num*px*rate
                records.append((k,j,-num,px,fee,1))
                cash+=num*px-fee
                pos[j]-=num
            if pos[j]>0:
                urgent.add(j);pending[j]=0;delay+=1
            else:
                pos.pop(j);pending.pop(j,None)
            force=True
            if mode[h]==0:cd=3
            deep=raw<=.92*ref
            gates[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(ref+raw))
        assert set(pending)<=set(pos) and urgent<=set(pending)
        queue+=int(len(pending)>0);worst=max(worst,len(pos))
    return nav,np.array(records,dtype=FILL),[partial,miss,delay,blocked,queue,len(pending),worst]
"""
market_volume={}
env=dict(conto.__dict__,market_volume=market_volume)
exec(head+tail,env);simcap=env['simula']
def check(m,start,end,nav,f,dist,lag,bp,slip,part):
    op,lo,pc,obs,_,med,div=conto.griglia(m,m=='TR')
    i=f['day'].astype(int);j=f['id'].astype(int);qty=f['qty'];px=f['price'];fee=f['fee']
    assert obs[i,j].all() and (qty==np.floor(qty)).all()
    st=f['stop']==1
    ref=op[i,j].copy()
    ref[st]=np.minimum(ref[st],pc[i[st],j[st]]*(1-dist[i[st]-lag,j[st]]))*(1-slip/10000)
    assert np.all(np.isclose(px,ref,rtol=0,atol=1.e-9)|((~st)&(qty<0)&np.isclose(px,ref*(1-slip/10000),atol=1.e-9,rtol=0)))
    np.testing.assert_allclose(fee,1+abs(qty*px)*bp/10000,atol=1.e-10,rtol=0)
    if part:
        ij,idx=np.unique(np.stack([i,j]),axis=1,return_inverse=True)
        total=np.bincount(idx.reshape(-1),weights=np.abs(qty))
        assert (total<=np.floor(part*market_volume[m][tuple(ij)])).all()
        assert (total<=np.floor(part*med[tuple(ij)])).all()
    cash=10000-np.bincount(i-start,weights=qty*px+fee,minlength=end-start).cumsum()
    assert np.max(np.cumsum(qty*px+fee),initial=0)<10000.000001
    u,rev=np.unique(j,return_inverse=True)
    pos=np.zeros((end-start,len(u)));np.add.at(pos,(i-start,rev),qty)
    pos=pos.cumsum(0);assert pos.min(initial=0)>=0
    value=cash+(pos*op[start+1:end+1,u]).sum(1)
    if div is not None:value+=np.cumsum((pos*div[start+1:end+1,u]).sum(1))
    err=np.max(abs(value-nav[1:]));assert err<1.e-6
    return err
def job(g):
    res=[]
    with np.load(q23/f'distanze/{g}_I.npz') as dist:
        for m in M:conto.carica(m)['dist']=dist[m]
    for m in M:
        result={}
        with np.load(out/f'vig_{g}_{m}.npz') as prev, np.load(out/f'est_{g}_{m}.npz') as ext, np.load(out/f'{g}_{m}.npz') as old:
            mo=ext['mo'];st=mo[48];en=mo[-1];days=pd.DatetimeIndex(ext['dates'])
            for tag in ['BP','BA','VA','D','R']:
                ar=old if tag in ('D','R') else ext
                arr=[]
                for field in A.fields:
                    v=ar[tag+'_'+field]
                    arr.append(np.pad(v,[(st,1)]+[(0,0)]*(v.ndim-1),mode='edge'))
                ids,w,mode,br,cap,shock=arr;dist=A.Dist(m,br)
                for sc,part in [('base',0.),('ritardo',0.),('base',.1),('ritardo',.1),('severo',.01)]:
                    lag,bp,slip,_=stress[sc]
                    v,f,details=simcap(m,ids,w,mode,dist,cap,st,en,lag=lag,bp=bp,slip=slip,volume=part,intere=1,shock=shock)
                    err=check(m,st,en,v,f,dist,lag,bp,slip,part)
                    assert U[f'{g}_{m}_B'][f['id']].all()
                    key=tag+'_'+sc
                    if not part:
                        same(v,prev[key]);same(f,prev[key+'_ord'])
                        continue
                    result[key]=v;result[key+'_ord']=f
                    ann=lambda i:100*((v[mo[i]-st]/v[0])**(365.2425/(days[mo[i]]-days[st]).days)-1)
                    res.append([g,m,tag,sc,part,ann(82),100*(v/np.maximum.accumulate(v)-1).min(),v[-1],len(f),f['fee'].sum(),ann(72),*details,err])
        np.savez_compressed(out/f'cap_{g}_{m}.npz',**result)
    print(g,flush=True)
    return res
if __name__=='__main__':
    for m in M:
        days=pd.DatetimeIndex(conto.carica(m)['dates']);conto.griglia(m,m=='TR')
        if m=='TR':
            with np.load(root/'conto_TR/barre.npz') as z:market_volume[m]=z['raw'][:,:,4].copy()
        else:
            with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as z:
                ii=pd.DatetimeIndex(z['dates']).get_indexer(days);assert ii.min()>=0
                market_volume[m]=z['volume'][ii]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        res=pool.map(job,groups,chunksize=1)
    f=pd.DataFrame(sum(res,[]),columns='gruppo area metodo scenario quota CAGR maxDD saldo ordini costi CAGR24_25 acquisti_limitati vendite_limitate stop_incompleti rifiuti sedute_in_coda coda_finale posizioni_max errore'.split())
    assert len(f)==1395
    f.to_csv(out/'capienza.csv',index=False,float_format='%.16g')
    f['ambito']=np.where(f.gruppo=='FULL','catalogo','panieri')
    f.groupby(['area','ambito','metodo','scenario']).median(numeric_only=True).reset_index().to_csv(root/'W28/capienza.csv',index=False,float_format='%.11g')
    print(len(f),f.errore.max(),f.coda_finale.sum())
