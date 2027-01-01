from durata import *
from math import floor
variants=['vicino','alto','9525','9550','9600']
def sets0(t,age):
    return {('F_PC',g):t.decisions('F_PC',g,age) for g in original}|{('F_PC',g):schedules(t,g,age) for g in ['Stabile5','Mese3']}|{('F_A','Progressivo_debole'):t.decisions('F_A','Progressivo_debole',age)}
class Control:
    def __init__(self,n):
        self.on=np.zeros(n,dtype=bool)
    def set(self,variant,dec):
        self.on[:]=False
        for h,a,b in sorted(dec.values(),key=lambda z:z[0]):
            self.on[h:h+len(a)]=False
            self.on[h+len(a):]=True
        self.method=variant
        self.scale=int(variant)/1e4 if variant.isnumeric() else .95
    def size(self,h,x):
        if self.method=='vicino':return floor(.95*x+.5)
        if self.method=='alto':return ceil(.95*x)
        return floor(self.scale*x)
def run_E(m):
    t=Market(m);truth=t.z.copy();ctrl=Control(len(t.d));go=engine(m,execplan=ctrl)
    ref=t.go
    rows=defaultdict(list);stash={};choose=set()
    def step(amount,age,first):
        t.si={};t.go=ref;t.cap=round(amount*t.fx[0],2);t.z={s:ref(t.j,s,'Z',t.ix,t.cap)[0]/t.fx for s in S}
        t.rz={s:t.ret(t.z[s]) for s in S};t.ib={s:ref(t.j,s,'I150',t.ix,t.cap)[0]/t.fx for s in S}
        if amount==10000:
            for s in S:np.testing.assert_array_equal(t.z[s],truth[s])
        sets=sets0(t,age)
        prior={}
        for (k,g),dec in sets.items():
            if not first and not any((k,g,r) in choose for r in variants):continue
            f8=t.decisions(k,'F8M',age)
            for s in S:
                prior[k,g,s]=t.run(dec,s),t.run(f8,s)
        t.go=go;cache={}
        for (k,g),dec in sets.items():
            for r in variants:
                if not first and (k,g,r) not in choose:continue
                ctrl.set(r,dec)
                for s in S:
                    a0,f8=prior[k,g,s]
                    tag=dict(area=m,ingresso=k,regola=g,esecuzione=r,scenario=s,capitale=amount,eta=age)
                    def sim(actions):
                        ids,W=t.compose(actions)
                        key=r,s,ctrl.on.tobytes(),hashlib.sha256(ids[W>0].tobytes()+W.tobytes()).digest()
                        if key not in cache:
                            y,o,*_=go(ids,s,'Z',t.ix,t.cap,W)
                            err,mn,book=tc.audit(t.e,o,t.ix,y,s,t.cap)
                            cache[key]=y/t.fx,o,err,mn
                        return cache[key]
                    v,o,err,mn=sim(dec);z,oz,ez,mz=sim({})
                    if ctrl.on.any():
                        end=np.flatnonzero(ctrl.on)[0]+S[s][0]-t.ix+1
                        np.testing.assert_array_equal(v[:end],a0[:end]);np.testing.assert_array_equal(z[:end],t.z[s][:end])
                    else:
                        np.testing.assert_array_equal(v,a0);np.testing.assert_array_equal(z,t.z[s])
                    st=stats(t,v,s,f8);y=t.ret(v);a=t.ret(z);p=t.strong
                    fees=lambda e:(e['fee']/t.fx[e['day']-t.ix]).sum()
                    rows['rientro_E' if first else 'sensibilita_E'].append(dict(**tag,cambi=len(dec),**st,errore=max(err,ez),cassa_min=min(mn,mz),ordini=len(o),spese=fees(o),z_mod=z[-1],vsZmod=v[-1]-z[-1],ord_Zmod=cp(a[~p]),forti_Zmod=cp(a[p]),sotto_Zmod=((y-a)[p]<-1e-10).sum() if p.any() else np.nan,effetto_esecuzione=v[-1]-a0[-1],effetto_suZ=z[-1]-t.z[s][-1]))
                    if not first:continue
                    if s in ('c2','s2') and (st['rigoroso']==1 or (not p.any() and st['proprio_rigoroso']==1)):
                        choose.add((k,g,r))
                    code='_'.join([k,g,r,s])
                    for l,u in [('',v),('_ordini',o),('_Zmod',z),('_Zmod_ordini',oz)]:stash[code+l]=u
                    for i,n in enumerate(t.names):
                        rows['mesi_E'].append(dict(**tag,mese=n,forte=int(p[i]),proprio=int(t.rz[s][i]>=np.log(1.1)),cambio=int(i in dec),r_pct=np.expm1(y[i])*100,Z_pct=np.expm1(t.rz[s][i])*100,vsZ_pp=100*(np.exp(y[i])-np.exp(t.rz[s][i])),vsF8_pp=100*(np.exp(y[i])-np.exp(t.ret(f8)[i])),vsZmod_pp=100*(np.exp(y[i])-np.exp(a[i]))))
        print(m,amount,age,len(cache),len(choose),flush=True)
    step(10000,0,True)
    np.savez_compressed(PRIV/(m+'_E.npz'),**stash)
    if choose:
        for amt in [9000,11000]:step(amt,0,False)
        for age in range(1,21):step(10000,age,False)
    for k,data in rows.items():pd.DataFrame(data).to_parquet(PRIV/(m+'_'+k+'.parquet'),index=False)
    return list(rows)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(run_E,areas))
    for k in sorted(set().union(*keys)):
        save(pd.concat([pd.read_parquet(PRIV/(m+'_'+k+'.parquet')) for m,sub in zip(areas,keys) if k in sub],ignore_index=True),k)
