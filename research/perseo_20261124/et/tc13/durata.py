from calcolo import *
from math import ceil
extra=[a+str(n) for a,ns in [('Deficit',[1,2,4]),('Accumulo',[1,2,4]),('Stabile',[3,5,7]),('Mese',[2,3,4])] for n in ns]
original=['F8M','Conferma','Unanime','Progressivo','Scala8']
def dyn(g,F,n):
    # F contiene la vigilia seguita soltanto da letture successive. n è il numero di segnali del calendario.
    a=g[:-1];k=int(g[-1]);u=max(0.,-F[0]);mass=0.
    for i in range(1,n-2):
        mass+=max(F[i],0.)
        if F[i]<=0:continue
        if a=='Deficit' and i>=ceil(u*21*k/2-1e-10):return i
        if a=='Accumulo' and mass>=u*k/2-1e-12:return i
        if a=='Stabile' and i>=k and np.count_nonzero(F[i-k+1:i+1]>0)>k/2:return i
        if a=='Mese' and i>=ceil(n*k/6):return i
    return n-2
def schedules(t,g,age=0):
    dec={}
    for u in range(len(t.names)):
        a=t.signal('F_PC',age,u)
        if a is None:continue
        h,p,F=a[:3];n=len(p)
        l=dyn(g,F,n)
        for i in range(1,n-2):
            # Le letture sostituite dopo la decisione non spostano il rientro già avvenuto.
            for val in [-1,1]:
                r=dyn(g,np.r_[F[:i+1],np.full(n-i-1,val)],n)
                assert min(r,i+1)==min(l,i+1)
        dec[u]=(h,p[:l],np.ones((l,2)))
    return dec
def decomposition(t,o,v,book,u):
    s,b=t.mm[u:u+2];ix=t.ix;fx=t.fx
    prev=o[o['day']<s];tr=o[(o['day']>=s)&(o['day']<b)]
    q=np.bincount(prev['id'],prev['qty'],minlength=t.e['op'].shape[1]);active=np.flatnonzero(q)
    ini=v[s-ix]*fx[s-ix];mult=100/(fx[b-ix]*v[s-ix])
    av=t.e['op'];div=t.e['div']
    mark=np.nan_to_num(av[s])*q;assert abs(mark.sum()-book[s-ix,2])<1e-6
    pnl=sum(q[j]*(av[b,j]-av[s,j]+div[s+1:b+1,j].sum()) for j in active)
    change=sum(qty*(av[b,j]-p+div[k+1:b+1,j].sum()) for k,j,qty,p,c,stop in tr)
    costs=-tr['fee'].sum()
    assert abs(mult*(pnl+change+costs)+100*(fx[s-ix]/fx[b-ix]-1)-100*np.expm1(t.ret(v)[u]))<1e-7
    return dict(cassa=100*book[s-ix,0]/ini,investito=100*mark.sum()/ini,iniziali=pnl*mult,operazioni=change*mult,spese=costs*mult,n_ordini=len(tr)),100*mark/ini
def do(m):
    t=Market(m);rows=defaultdict(list);stash={}
    z0=t.z.copy();r0=t.rz.copy();i0=t.ib.copy()
    sets={('F_PC',g):schedules(t,g) if g in extra else t.decisions('F_PC',g) for g in original+extra}
    sets['F_A','Progressivo_debole']=t.decisions('F_A','Progressivo_debole')
    sets['F_A','F8M']=t.decisions('F_A','F8M')
    watch=[('F_PC',g) for g in ['F8M','Conferma','Unanime']]+[('F_A','Progressivo_debole')]
    for quant,amount in [('base',10000),('vicino',10000),('alto',10000),('base',9000),('base',11000)]:
        t.go=engine(m,quant);t.si={};t.cap=round(amount*t.fx[0],2)
        keys=list(sets) if amount==10000 else watch
        t.z={s:t.go(t.j,s,'Z',t.ix,t.cap)[0]/t.fx for s in S} # Z a due colonne con la stessa regola di esecuzione
        reference={s:t.run({},s,full=True) for s in S}
        t.z={s:reference[s][0] for s in S};t.rz={s:t.ret(t.z[s]) for s in S}
        t.ib={s:t.run({},s,'I150') for s in S}
        for sc in S:
            rz=t.rz[sc];p=t.strong
            z,oz,bz,errz,mnz,*_=reference[sc]
            if amount==10000 and quant=='base':np.testing.assert_array_equal(z,z0[sc])
            tag0=dict(area=m,scenario=sc,metodo=quant,capitale=amount)
            tag1='_'.join([quant,str(amount),sc])
            stash[tag1+'_Z']=z;stash[tag1+'_Z_ordini']=oz
            for k,g in keys:
                tag=dict(**tag0,ingresso=k,regola=g)
                dec=sets[k,g];f8=t.run(sets[k,'F8M'],sc)
                v,o,book,err,mn,ids,W=t.run(dec,sc,full=True)
                name=tag1+'_'+k+'_'+g
                for field,value in zip(['','_ordini','_libro','_piano','_pesi'],[v,o,book,ids[t.ix:],W[t.ix:]]):stash[name+field]=value
                y=t.ret(v);a=r0[sc];r=stats(t,v,sc,f8)
                if amount==10000 and quant=='base' and g not in extra:
                    with np.load(PRIV/(m+'_conti.npz')) as orig:np.testing.assert_array_equal(v,orig[sc+'_'+k+'_'+g])
                delta=y-a;ok0=amount==10000 and v[-1]>z0[sc][-1]+1.e-7 and delta[~p].sum()>1.e-10
                rows['estensione'].append(dict(**tag,cambi=len(dec),durata=np.mean([len(h[1]) for h in dec.values()]) if dec else 0,
                   Z=z[-1],Zord=cp(rz[~p]),Zpicchi=cp(rz[p]),errore=max(err,errz),cassa_min=min(mn,mnz),
                   pieno_originale=int(ok0 and delta[p].min()>=-1.e-10 and delta[p].sum()>=-1.e-10) if p.any() and amount==10000 else np.nan,
                   dOrd_originale=cp(y[~p])-cp(a[~p]),dPicchi_originale=cp(y[p])-cp(a[p]),**r))
                if amount==10000 and quant=='base':
                    for u,n in enumerate(t.names):
                        length=len(dec[u][1]) if u in dec else 0
                        h=t.mm[u]-1;opening=h+length+S[sc][0]
                        rows['mesi_D'].append(dict(**tag,mese=n,forte=int(p[u]),proprio=int(rz[u]>=np.log(1.1)),durata=length,
                            decisione=t.d[h].date() if length else None,primo=t.d[h+length].date() if length else None,
                            segnale=t.d[h+length].date() if length else None,apertura=t.d[opening].date() if length and opening<len(t.d)-1 else None,
                            saldo=v[t.mt[u+1]],r_pct=100*np.expm1(y[u]),Z_pct=100*np.expm1(rz[u]),vsZ_pp=100*(np.exp(y[u])-np.exp(rz[u])),vsF8_pp=100*(np.exp(y[u])-np.exp(t.ret(f8)[u]))))
                if (k,g) in watch and quant=='base':
                    for u in np.flatnonzero(t.union):
                        c,hold=decomposition(t,o,v,book,u);cz,hz=decomposition(t,oz,z,bz,u)
                        rows['attribuzione'].append(dict(**tag,mese=t.names[u],cambio=int(u in dec),forte=int(p[u]),proprio=int(rz[u]>=np.log(1.1)),gap=50*(abs(hold-hz).sum()+abs((hold-hz).sum())),**c,
                          **{'Z_'+key:value for key,value in cz.items()},**{'d_'+key:c[key]-cz[key] for key in c},scarto=100*(np.exp(y[u])-np.exp(rz[u]))))
    for k,data in rows.items():pd.DataFrame(data).to_parquet(PRIV/(m+'_'+k+'.parquet'),index=False)
    np.savez_compressed(PRIV/(m+'_D.npz'),**stash)
    print(m,t.count,flush=True)
    return list(rows)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(do,areas))
    collect(keys[0])
