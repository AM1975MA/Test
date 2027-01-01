from common3 import *
# Unico cambiamento di logica nel motore E/J: portafoglio attivo con lunghezza arbitraria prima della difesa.
def compile_engine(e,m,capital):
    source=Path('x3/motore.py').read_text()
    assert source.count('cash=10000.')==1 and source.count('traccia=None):')==1
    source=source.replace('cash=10000.','cash=capital').replace('traccia=None):','traccia=None,scelte=None):')
    line='            plan_cash=max(0.,1.-sum(tar.values()))'
    assert source.count('\n'+line)==1
    patch="""            if scelte is not None and scelte[h] is not None:
                rows=scelte[h]
                mass=sum(tar.values())
                tar={j:mass*x for j,x in rows if mass*x>0}
                assert len(tar)<=len(rows) and sum(tar.values())<=mass+1.e-10
"""
    source=source.replace('\n'+line,'\n'+patch+line,1)
    env={'capital':capital}
    exec(compile(source,'x8_op3','exec'),env)
    return env['prepara'](e,tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,),e['vol'])
def build(g):
    tag=key(m,g)
    with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=(z[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(f'data/orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    ids,w,q=zplans(m,g)
    flags=cal[cal.gruppo==g].sort_values('mese').stallo.to_numpy().astype(bool)
    variants=['Z','AK','A2','AI','RK','MK','R2eq','AKr','A2r']
    plans={k:[None]*len(d) for k in variants}; namesets=[]
    with np.load(D/'segnali'/f'{tag}.npz') as ar:
        for i,(a,b,flag) in enumerate(zip(mo,mo[1:],flags)):
            if not flag:namesets.append({});continue
            groups={}
            for k in 'ARM':
                pre=f'{i}_{k}_'
                j=ar[pre+'ids'];n=int(ar[pre+'K'])
                iv=ar[pre+'inversi'];ss=ar[pre+'scale']
                assert len(j)==len(np.unique(j)) and max(j)<len(names) and 1<=n<=len(j)
                cnt=min(2,len(j));ww=np.full(n,1/n);ww2=np.full(cnt,1/cnt)
                groups[k+'K']=(j[:n],ww)
                if k=='A':
                    groups.update(A2=(j[:cnt],ww2),AI=(j[:n],iv),AKr=(j[:n],ww*ss[0]),A2r=(j[:cnt],ww2*ss[1]))
                if k=='R':groups['R2eq']=(j[:cnt],ww2)
            namesets.append({k:set(v[0].tolist()) for k,v in groups.items()})
            for k,(jj,ww) in groups.items():
                assert abs(ww.sum()-1)<1.e-9 or (k.endswith('r') and ww.sum()<=1+1.e-10)
                li=list(zip(jj.tolist(),ww.tolist()))
                plans[k][a-1:b-1]=[li]*(b-a)
    rows=[];info=[];ar={};flows=[]
    with np.load(P/'conti'/f'{tag}.npz') as ref:
        for sc,(lag,volume,bp,slip) in tc.S.items():
            nav={}
            for k in (variants if sc=='c1' else ['Z','AK']):
                y,o,logs,a=sim(m,ids,w,mode,dist,cp,0,len(d)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=int(e['bm']),margine_asta=pad,scelte=plans[k])
                v=y/fx;nav[k]=v
                if k=='Z':
                    np.testing.assert_array_equal(v,ref[sc+'Z'])
                    np.testing.assert_array_equal(o,ref[sc+'Z_o'])
                else:
                    stop=mo[np.argmax(flags)] if flags.any() else len(d)-1
                    np.testing.assert_array_equal(v[:stop+1],nav['Z'][:stop+1])
                err,mc,book=tc.audit(e,o,0,y,sc,cap)
                ar[sc+k]=v;ar[sc+k+'_o']=o
                info.append(dict(area=m,gruppo=g,sc=sc,metodo=k,err=err,cassa=mc,ordini=len(o),stop=o['stop'].sum(),identicoZ=int(np.array_equal(v,nav['Z']))))
                pos={};cursor=0
                orders=np.searchsorted(o['day'],mo)
                fees=o['fee']/fx[o['day']]
                for i,(a,b,flag) in enumerate(zip(mo,mo[1:],flags)):
                    l,r=orders[i:i+2]
                    seen=np.nan;held=np.nan;planned=np.nan;active=np.nan
                    if k!='Z' and flag:
                        chosen=namesets[i][k];planned=len(chosen)
                        # Rilevazione della prima seduta con segnale del mese e di quelle successive.
                        until=b+lag-1
                        while cursor<len(o) and o['day'][cursor]<a+lag-1:
                            trade=o[cursor];pos[trade['id']]=pos.get(trade['id'],0)+trade['qty'];cursor+=1
                        reached=set();live=[]
                        for day in range(a+lag-1,min(until,len(d)-1)):
                            while cursor<len(o) and o['day'][cursor]==day:
                                trade=o[cursor];pos[trade['id']]=pos.get(trade['id'],0)+trade['qty']
                                if trade['qty']>0 and trade['id'] in chosen:reached.add(trade['id'])
                                cursor+=1
                            heldnow={j for j in chosen if pos.get(j,0)>0}
                            reached.update(heldnow);live.append(len(heldnow))
                        seen=len(reached);held=np.mean(live) if live else np.nan;active=max(live,default=0)
                    rows.append(dict(area=m,gruppo=g,sc=sc,metodo=k,mese=d[a].strftime('%Y-%m'),stallo=int(flag),nav0=v[a],nav1=v[b],r=100*(v[b]/v[a]-1),
                                target=planned,raggiunti=seen,mediadet=held,punta=active,totali=book[a+1:b+1,3].mean(),costi=fees[l:r].sum(),ordini=r-l,stop=o['stop'][l:r].sum(),esposto=np.mean(book[a+1:b+1,2]/y[a+1:b+1])*100))
                for first,end,per in [(0,36,'2022-24'),(36,58,'2025-26'),(0,12,'2022'),(12,24,'2023'),(24,36,'2024'),(0,24,'2022-23')]:
                    aa=mo[first];bb=mo[end];vv=v[aa:bb+1]
                    ages=age(v[:bb+1])[aa:]
                    flows.append(dict(area=m,gruppo=g,sc=sc,metodo=k,periodo=per,nav0=vv[0],nav1=vv[-1],tot=100*(vv[-1]/vv[0]-1),dd=dd(vv),eta_max=int(ages.max()),eta_fine=int(ages[-1]),
                                       eta_interna=age(vv).max(),vol=np.std(vv[1:]/vv[:-1]-1,ddof=1)*np.sqrt(252)*100))
    np.savez_compressed(D/'conti'/f'{tag}.npz',**ar)
    return rows,info,flows
if __name__=='__main__':
    (D/'conti').mkdir(exist_ok=True)
    full=pd.read_parquet(D/'date.parquet')
    allrows=[];audit=[];totals=[];clock=time.monotonic()
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:]
        cap=round(10000*fx[0],2);pad=np.broadcast_to(0.,e['op'].shape)
        sim=compile_engine(e,m,cap);cal=full[full.area==m]
        with mp.get_context('fork').Pool(int(os.getenv('OP3_WORKERS','6'))) as pool:
            for i,(a,b,c) in enumerate(pool.imap(build,G)):
                allrows+=a;audit+=b;totals+=c
                if i%10==0:print(m,i,round(time.monotonic()-clock,1),flush=True)
        del sim,e
    for name,y in [('mensili',allrows),('audit',audit),('percorsi',totals)]:
        df=pd.DataFrame(y)
        df.to_parquet(D/(name+'.parquet'),index=False)
        if name=='audit':
            assert len(df)==93*15
            g=df.groupby('area').agg(n=('err','size'),errore=('err','max'),cassa_min=('cassa','min'),ordini=('ordini','sum'),stop=('stop','sum')).reset_index()
            save3(g,'audit');print(g.to_string(index=False))
        else:save3(df[df.gruppo=='FULL'],name)
