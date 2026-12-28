from regole import *
CAP=old.CAP
def engine(policy):
    src=CAP.head+CAP.tail
    src=src.replace('pending={};urgent=set()', 'deferred={};skips=0;later=0;pending={};urgent=set()')
    src=src.replace('            pending.clear()', '            pending.clear();deferred.clear()')
    src=src.replace('            target=pending.copy()','''            target=pending.copy()
            for j,(amount,birth) in deferred.items():target[j]=amount''')
    mark='            delta=fill(j,wanted)'
    assert src.count(mark)==1
    src=src.replace(mark,'''            if wanted>0:
                birth=deferred.get(j,(0,k))[1]
                known=med[k,j]
                if not (known>0 and wanted<=floor(volume*known)):
                    if POLICY==1:
                        skips+=1
                        continue
                    if k-birth<2:
                        deferred[j]=(target[j],birth)
                        later+=1
                        continue
                deferred.pop(j,None)
'''.replace('POLICY',str(policy))+mark)
    src=src.replace('            num=fill(j,pos[j])','            deferred.pop(j,None)\n            num=fill(j,pos[j])')
    src=src.replace('queue,len(pending),worst]','queue,len(pending),worst,skips,later]')
    return old.mot.mot.build(src)
custom={'rinuncia':engine(1),'rinvio':engine(2)}
def run(m,k,pl,end,s):
    if s in custom:
        ids,wt,mode,br,cp,shock=pl[:6]
        dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
        v,f,lim=custom[s](m,ids,wt,mode,dist,cp,0,end,1,15,10,1,.10,shock)
        er=CAP.check(m,0,end,v,f,dist,1,15,10,.1)
        return v,f,lim,er
    v,f,lim,er,_=old.run(m,k,pl,0,end,s,{})
    return v,f,list(lim)+[0,0],er
def exposure(m,v,f):
    op,lo,pc,obs,_,med,div=conto.griglia(m,m=='TR')
    k=f['day'].astype(int);j=f['id'].astype(int)
    # Quota a mercato alle aperture prima dei nuovi ordini.
    cash=10000-np.bincount(k,weights=f['qty']*f['price']+f['fee'],minlength=len(v)-1).cumsum()
    if div is not None:
        u,rev=np.unique(j,return_inverse=True)
        pos=np.zeros((len(v)-1,len(u)));np.add.at(pos,(k,rev),f['qty'])
        cash+=np.cumsum((pos.cumsum(0)*div[1:len(v),u]).sum(1))
    ratio=(1-cash/v[1:])*100
    assert ratio.min()>-1e-6 and ratio.max()<100.00001
    return ratio.mean(),(ratio<.00001).sum()
def record(m,g,k,sc,f,v,lim,ex,days):
    result=dict(area=m,gruppo=g,metodo=k,scenario=sc,**metric(v,days))
    result.update(ordini=len(f),stop=int(f['stop'].sum()),costi=f['fee'].sum(),esposto=ex[0],liquido=ex[1],
        nominale=abs(f['qty']*f['price']).sum(),impronta=hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest())
    result.update(dict(zip("acquisti_limitati vendite_limitate stop_limitati bloccati sedute_coda residui max_titoli rinunce attese".split(),lim)))
    return result
def sim(job):
    g,m=job
    z,a,b,ac,mc,cv,cf=setup(g,m)
    end=z['mo'][-1];days=pd.DatetimeIndex(z['dates']);ix=a['ix']
    cut=z['mo'][44 if g.endswith('A') else 54]
    ref=b['RELATIVA']
    tiny,aa,mm=modelli(tuple(x[:cut+1] for x in ref),{k:x[ix<cut] for k,x in a.items()},cut)
    np.testing.assert_array_equal(ac[:,ix<cut],aa)
    for k in rules:
        for xx,yy in zip(b[k],tiny[k]):np.testing.assert_array_equal(xx[:cut],yy[:cut])
    data=dict(mo=z['mo'],dates=z['dates'],azioni=ac,marginale=mc,
              pesi=np.stack([b[k][1][:-1] for k in names]),cambio=b['CAMBIO'][0][:-1])
    rows=[];err=0;prefix=0
    for j,s in enumerate(scenes+['rinvio','rinuncia']):
        ll=[];vv=[];hsh={};ind=[];cache={}
        for i,k in enumerate(names if j<5 else ['INSIEME','RELATIVA']):
            pl=b[k]
            key=tuple(y.tobytes() for y in [pl[0],pl[1],pl[6],pl[7]])
            if key not in cache:
                v,f,lim,e=run(m,k,pl,end,s)
                assert z['keep'][f['id']].all() and (v>0).all() and np.isfinite(v).all()
                assert (CAP.market_volume[m][f['day'],f['id']]>0).all()
                cache[key]=(v,f,lim,e,exposure(m,v,f))
            v,f,lim,e,ex=cache[key]
            if j<5 and i<3:
                np.testing.assert_array_equal(v,cv[j][i])
                assert hashlib.sha256(f.tobytes()).hexdigest()==cf[j][i]
            row=record(m,g,k,s,f,v,lim,ex,days);rows.append(row)
            if j<5 and k=='REL_R':assert row['impronta']==refB.loc[m,g,s]
            if (j==3 and k in ('INSIEME','CAMBIO','PARI','MEDIA_D')) or (j>=5 and k=='INSIEME'):
                stub=tuple(np.pad(y[:cut+1],[(0,end-cut)]+[(0,0)]*(y.ndim-1)) for y in (tiny[k] if k in tiny else pl))
                sv,sf,*_=run(m,k,stub,cut,s)
                np.testing.assert_array_equal(sv,v[:cut+1])
                np.testing.assert_array_equal(sf,f[f['day']<cut]);prefix+=1
            err=max(err,e)
            if row['impronta'] not in hsh:
                hsh[row['impronta']]=len(ll);ll.append(f);vv.append(v)
            ind.append(hsh[row['impronta']])
        s1=str(j)
        data['r'+s1]=np.array(ind);data['v'+s1]=np.stack(vv)
        if g=='FULL' or j==3:
            data['f'+s1]=np.concatenate(ll);data['b'+s1]=np.cumsum([0]+[len(f) for f in ll])
    np.savez_compressed(Q/f'run_{g}_{m}.npz',**data)
    pd.DataFrame(rows).to_csv(Q/f'conti_{g}_{m}.csv',index=False)
    print(g,m,len(rows),prefix,err,flush=True)
    return [g,m,len(rows),prefix,err,sum(r['ordini'] for r in rows)]
if __name__=='__main__':
    old.mot.mot.s.setup_market()
    refB=pd.read_csv(old.q/'universiB.csv.gz').query('metodo=="REL_R"').set_index(['area','gruppo','scenario']).impronta
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        report=pool.map(sim,[(g,m) for g in (sys.argv[1:] or gruppi) for m in aree],chunksize=1)
    if not sys.argv[1:]:
        salva("verifiche",report,"gruppo area conti prefissi erroreNAV eseguiti".split())
        pd.concat([pd.read_csv(Q/f'conti_{g}_{m}.csv') for g in gruppi for m in aree]).to_csv(Q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
