"""Eseguire da tmp. Il motore conserva lo stato all'inizio della giornata, prima dei dividendi e degli ordini."""
import sys,inspect
sys.path.insert(0,'../op3')
import engine
from common3 import *
from scipy.stats import spearmanr
U=Path('../pv');T=Path('../va/out')
def table(v,n,private=False):
    df=pd.DataFrame(v)
    df.to_csv((U if private else T)/(n+'.csv'),index=False,float_format='%.12g')
    return df
def read_np(path):
    with np.load(path) as a:return dict(a)
def compile_snap(e,m,capital):
    # Stessa estensione per un numero arbitrario di ETF usata da OP3.
    gen=inspect.getsource(engine.compile_engine)
    state='cash,acc,cd,last_f,last_cash,force,watch,cost,pending,urgent,pos,gates,last,memo'
    hook="""    source=source.replace('scelte=None):','scelte=None,save=None,restore=None):')
    line='        for k in range(start,end+1):'
    assert source.count(line)==1
    change='''        if restore is not None:
            @STATE@=tuple(x.copy() if isinstance(x,(dict,set)) else x for x in restore)
        for k in range(start,end+1):
            if save is not None and k in save:
                save[k]=tuple(x.copy() if isinstance(x,(dict,set)) else x for x in (@STATE@))'''
    source=source.replace(line,change).replace('k==end or h<start','k==end or h<0')
""".replace('@STATE@',state)
    gen=gen.replace('    env={',hook+'    env={')
    env={'np':np,'Path':Path};exec(gen,env)
    return env['compile_engine'](e,m,capital)
def environment(area):
    global m,e,d,names,fx,cap,mo,pad,sim,ind,groups,univ,kn,dec,st,rets,close
    m=area;e,d,names,fx=loadmk(m);cap=round(10000*fx[0],2);mo=e['mo'];ind=int(e['bm'])
    pad=np.broadcast_to(0.,e['op'].shape);sim=compile_snap(e,m,cap)
    univ=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[names]
    groups=univ.gruppo17.to_numpy()
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        i=pd.DatetimeIndex(raw['dates']).get_indexer(d);assert i.min()>=0 and (np.diff(i)==1).all()
        close=raw['close'][i]
    with np.errstate(divide='ignore',invalid='ignore'):
        r=(close[1:]+e['div'][1:])/close[:-1]-1
    rets=np.vstack([np.zeros((1,len(names))),np.where(np.isfinite(r)&(r> -1),r,0.)])
    dec=pd.read_parquet(D/'decisioni.parquet').query("area==@m and regola=='A'").sort_values(['gruppo','mese'])
    st=pd.read_parquet(D/'date.parquet').query('area==@m').sort_values(['gruppo','mese'])
    np.savez(U/f'{m}_dates.npz',days=e['days'],mo=mo,fx=fx)
def book(g):
    tag=key(m,g)
    with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=(z[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(f'data/orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    ids,w,q=zplans(m,g)
    def run(sc,plan=None,start=0,end=None,save=None,restore=None,free=False):
        lag,volume,bp,slip=tc.S[sc]
        if free:bp=slip=0
        y,o,*_=sim(m,ids,w,mode,dist,cp,start,len(d)-1 if end is None else end,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=ind,margine_asta=pad,scelte=plan,fisso=int(not free),save=save,restore=restore)
        return y,o
    return ids,w,q,run
def targets(g,ids,w):
    tag=key(m,g);kplan=[None]*len(d);actual=[]
    with np.load(D/'segnali'/f'{tag}.npz') as u:
        for i,(l,h) in enumerate(zip(mo[24:-1],mo[25:])):
            n=int(u[f'{i}_A_K']);rank=u[f'{i}_A_ids'];actual.append(n)
            if n==2:continue
            for t in range(l-1,h-1):
                old={int(j):float(p) for j,p in zip(ids[t],w[t]) if p>0 and j<len(names)}
                if len(old)!=2:continue
                first,second=old
                if n==1:kplan[t]=[(first,1.)]
                else:
                    rest=[second];picked={groups[first],groups[second]}
                    for j in rank:
                        if groups[j] in picked:continue
                        rest.append(int(j));picked.add(groups[j])
                        if len(rest)==n-1:break
                    size=sum(old.values())
                    kplan[t]=[(first,old[first]/size)]+[(r,old[second]/(size*len(rest))) for r in rest]
    return dict(B=[[(ind,1.)]]*len(d),K=kplan,Z=[None]*len(d)),np.array(actual)
def combine(plans,rules,months):
    out=[None]*len(d);assert len(rules)==len(months)-1
    for a,b,r in zip(months[:-1],months[1:],rules):
        if r!='Z':out[a-1:b-1]=plans[r][a-1:b-1]
    return out
def local(g):
    tag=key(m,g);ids,w,q,run=book(g);plans,K=targets(g,ids,w)
    src=read_np(D/'conti'/f'{tag}.npz');cal=st[st.gruppo==g]
    dates=dec[dec.gruppo==g]
    assert len(cal)==len(K)==58 and (K==dates.K).all()
    # I predittori sono separati dagli esiti memorizzati negli stessi archivi.
    weeks,pan=read(m,g);vmap={v['t']:v for v in pan}
    init=next(j for j in range(len(mo)) if mo[j]>=64)
    zz=src['c1Z'];ages=age(zz);data=[];logs=[];audit=[];labels={};isol={}
    with np.load(P/'previsioni'/f'{tag}.npz') as pred,np.load(D/'segnali'/f'{tag}.npz') as picks:
        for j in range(init,82):
            a,b=mo[j:j+2];t=a-1;v=vmap.get(t)
            if v is None:assert j<24;continue
            year=d[a].strftime('%Y-%m')
            def strength(x):
                return np.nan_to_num(rets[t-20:t+1,x])
            use=ids[t]<len(names)
            cont=np.sign(strength(ids[t,use])).mean(0)@w[t,use]
            row=dict(area=m,gruppo=g,mese=year,j=j,t=t,data=d[t].date(),maturita=(d[b+2].date() if b+2<len(d) else None),
                z21=np.log(zz[t]/zz[t-21]),zvol=np.diff(np.log(zz[t-21:t+1])).std(),dd=zz[t]/max(zz[:t+1])-1,
                mercato=np.log1p(strength(ind)).sum(),continuita=cont,disp=v['state'][1],corr=v['state'][3],n=v['n'])
            if j>=24:
                i=j-24;ar=pred[f'{t}_score'][:,0]
                np.testing.assert_array_equal(pred[f'{t}_ids'],v['j'])
                rk=np.lexsort((v['j'],-ar));kr=int(picks[f'{i}_R_K'])
                np.testing.assert_array_equal(picks[f'{i}_R_ids'],v['j'][rk])
                assert len(ar)==v['n'] and dates.mese.iloc[i]==year
                row.update(Kprev=K[i],costo=dates.costo_stimato.iloc[i],stallo=cal.stallo.iloc[i],disps=ar.std(),Kr=kr)
                # Variabili di esito di R. Non entrano fra i predittori.
                r=v['r'];z=rankdata(r);sr=rankdata(ar)
                def ic(s):
                    return np.corrcoef(s,z)[0,1] if np.std(z)>0 and np.std(s)>0 else np.nan
                shifted=np.roll(sr,1+(i*37)%(len(z)-1))
                row.update(IC=ic(sr),placebo=ic(shifted),Rpb=100*(r[rk[:kr]].mean()-r.mean()),uscite_non_valide=int((~v['ok']).sum()))
            data.append(row)
    for sc in tc.S:
        save={int(a):None for a in mo[init:-1]}
        y,o=run(sc,save=save)
        np.testing.assert_array_equal(y/fx,src[sc+'Z']);np.testing.assert_array_equal(o,src[sc+'Z_o'])
        err,mc,_=tc.audit(e,o,0,y,sc,cap)
        plan=combine(plans,np.where(cal.stallo,'K','Z'),mo[24:])
        ky,ko=run(sc,plan)
        with np.load((D/('attrib' if sc=='c1' else 'extra'))/f'{tag}.npz') as ref:
            k='ZK' if sc=='c1' else sc+'ZK'
            np.testing.assert_array_equal(ky/fx,ref[k]);np.testing.assert_array_equal(ko,ref[k+'_o'])
        audit.append(dict(area=m,gruppo=g,sc=sc,err=err,cassa=mc,ordini=len(o),prove=0,estese=0))
        if sc[0]!='c':continue
        for row in data:
            j=row['j'];a,b=mo[j:j+2];end=b+2
            if end>=len(d):continue
            plan=[None]*len(d);out={'Z':None}
            for alt in (['Z','B','K'] if j>=24 else ['Z','B']):
                plan[a-1:b-1]=plans[alt][a-1:b-1]
                for free in [False,True]:
                    v,ov=run(sc,plan,a,end,restore=save[a],free=free)
                    assert v[0]==y[a]
                    if alt=='Z' and not free:
                        np.testing.assert_array_equal(v,y[a:end+1])
                        np.testing.assert_array_equal(ov,o[(o['day']>=a)&(o['day']<end)])
                        audit[-1]['prove']+=1
                    if g=='FULL' and j in [24,42,59,72,80] and not free and alt!='Z':
                        yf,of=run(sc,plan,0,end)
                        np.testing.assert_array_equal(v,yf[a:])
                        np.testing.assert_array_equal(ov,of[of['day']>=a])
                        audit[-1]['estese']+=1
                    label=sc+alt+('g' if free else '')
                    if not free:row[label+'fee']=float((ov['fee']/fx[ov['day']]).sum())
                    row[label]=float(v[-1])
                    if alt!='Z':
                        row[label+'pb']=1.e4*np.log(row[sc+'Z'+('g' if free else '')]/v[-1])
                    if g=='FULL':isol[str(j)+label]=v
    if isol:np.savez_compressed(U/'ingressi'/f'{tag}.npz',**isol)
    return data,audit
def prepare():
    rows=[];aud=[];start=time.time();members={}
    for area in AREAS:
        environment(area)
        for g in G[1:]:
            members[area,g]=set(groups[univ[g].to_numpy(bool)])
        for k,(a,b) in enumerate(poolrun(local,G,6)):
            rows+=a;aud+=b
            if k%10==0:print(area,k,round(time.time()-start,1),flush=True)
    for g in G[1:]:
        other=g[:2]+('B' if g[-1]=='A' else 'A')
        assert not set.union(*(members[m,g] for m in AREAS))&set.union(*(members[m,other] for m in AREAS))
    x=pd.DataFrame(rows).sort_values(['area','gruppo','j'])
    q=x[x.j>=24];assert len(q)==5394 and not q.duplicated(['area','gruppo','j']).any()
    assert q[['IC','Rpb','disps']].notna().all().all()
    for k in ('B','Bg','K','Kg'):x[k]=(x['c1'+k+'pb']+x['c2'+k+'pb'])/2
    # Il segnale storico usa solo K pianificato e costo, non le esecuzioni future.
    x.rename(columns={'K':'beneficioK','Kprev':'K'},inplace=True)
    x.to_parquet(U/'campione.parquet',index=False)
    t=table(aud,'base',True)
    h=t.groupby('area',as_index=False).agg(scenari=('err','size'),errore=('err','max'),cassa=('cassa','min'),verifiche=('prove','sum'),dall_origine=('estese','sum'))
    h=h.merge(q.groupby('area',as_index=False).agg(mesi=('IC','size'),esiti=('c1Bpb','count'),uscite_non_valide=('uscite_non_valide','sum')))
    print(table(h,'base').to_string(index=False))
if __name__=='__main__':prepare()
