"""G8C. Mantiene solo posizioni possedute, senza incrementarle."""
from origine import *
import inspect
from capienza import change
def factories():
    s=Path('g3/rapido.cpp').read_text()
    s=change(s,'M tar;','M tar;set<int> hold;')
    s=change(s,'int j=ids[2*h+i];','int j=ids[2*h+i],old=int(countlog[4*h+i]);if(old>=0 && pos.count(old)){j=old;hold.insert(old);countlog[4*h+2+i]=1;}')
    s=change(s,'   memo.clear();\n   for(int j:keys(target))','   for(int j:hold)if(target.count(j))target[j]=min(target[j],get(pos,j));\n   memo.clear();\n   for(int j:keys(target))')
    s=change(s,'countlog[k]=pos.size();','')
    (R/'cambio.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g8priv/cambio.cpp -o g8priv/cambio.so'.split(),check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'","R/'cambio.so'")
    s=change(s,'def fast(sc,quote=q,band=.01):','def fast(sc,swap,quote=q,band=.01):')
    s=change(s,'cnt=np.zeros(n)','cnt=np.zeros((n,4));cnt[:,:2]=swap')
    d=globals().copy();exec(s,d)
    u=Path('gpriv/rep/f13/motore.py').read_text()
    u=change(u,'quote=None,bm=None):','quote=None,bm=None,swap=None):')
    u=change(u,'            tar={}\n','            tar={};hold=set()\n')
    u=change(u,'j=int(ids[h,i]); x=w[h,i]','j=int(ids[h,i]); x=w[h,i];old=int(swap[h,i])\n                if old>=0 and old in pos:j=old;hold.add(old)')
    u=change(u,'            memo.clear()\n','            for j in hold:\n                if j in target:target[j]=min(target[j],pos[j])\n            memo.clear()\n')
    b={};exec(u,b);return d['compiled'],b['prepara']
def cover(e,g,fac):
    fast,audit,j,w,q,*_=fac[0](e,g);b=getclosurevars(audit).nonlocals
    def py(sc,swap,y,o):
        ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if e['m']=='TR' else None,)
        sim=fac[1](e,ar,e['vol']);lag,f,bp,slip=S[sc]
        r=sim(e['m'],j,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=f,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=q,bm=int(e['bm']),swap=swap)
        verify(y,o,*r[:2])
    def check(sc,swap,y,o,c):
        real=np.where(c[:,2:]>0,swap,j)
        t=o['day'].astype(int)-S[sc][0];same=(o['id'][:,None]==swap[t])&(c[t,2:]>0)
        assert not ((o['qty']>0)&same.any(1)).any()
        return verifica.conto(e,sc,0,real,w,q,b['br'],b['cp'],b['dist'],y,o)
    return fast,py,check
def propose(e,plan):
    j,w,q=plan;n=len(w);bm=int(e['bm']);p=[{int(t):float(x) for t,x in zip(i,v) if x>0} for i,v in zip(j,w)]
    begins=[];ends=[];links=[];ss=np.full_like(j,-1)
    for h in range(63,n-1):
        a,b=p[h-1],p[h]
        if len(a)!=len(b) or set(a)==set(b) or min(q[h-1,0],q[h,0])<=0:continue
        sort=lambda u,v:sorted(set(u)-set(v),key=lambda k:(-u[k],k))
        old=sort(a,b);new=sort(b,a)
        if bm in old+new:continue
        end=h
        while end<min(h+5,n) and set(p[end])==set(b) and q[end,0]>0:
            for src,dst in zip(old,new):ss[end,j[end]==dst]=src
            end+=1
        begins.append(h);ends.append(end);links.append((old,new))
    a=np.array(begins,int);b=np.array(ends,int);assert (b[:-1]<=a[1:]).all()
    return a,b,links,ss
def variables(e,plan,mat,t,old,new):
    j,w,q=plan;v=t-1;op=e['op'];med=e['med'];div=e['div'];ok=e['ok']
    diff=[];risk=[];liq=[];hist=[]
    def amt(h,i):return 9500*q[h,0]*w[h,j[h]==i][0]
    for f,d in zip(old,new):
        pair=np.array([f,d]);start=max(0,t-64);p=op[start:t,pair];u=ok[start:t,pair]
        r=np.log((p[1:]+div[start+1:t,pair])/p[:-1]);valid=(u[1:]&u[:-1]).all(1)&np.isfinite(r).all(1)
        r=np.where(valid[:,None],r,0);gap=r[:,1]-r[:,0]
        diff.append([gap[-k:].sum() for k in (5,21,63)]+[gap[-21:].std(),valid.sum()/63])
        ov=e['gap'][t-21:t,pair];ov=np.where(np.isfinite(ov),ov,0.)
        corr=np.corrcoef(r.T)[0,1] if r.std(0).min()>1e-8 else 0
        risk.append([gap.std(),corr,(gap>0).mean(),(gap[-21:]>0).mean(),np.diff(ov,axis=1).sum(),np.diff(r.std(axis=0))[0]])
        value=np.array([amt(v,f),amt(t,d)])
        prior=np.nan_to_num(med[t,pair]*op[v,pair]);x=np.log1p(value/np.maximum(prior,1)*100)
        trend=np.log((1+np.nan_to_num(med[t,pair]))/(1+np.nan_to_num(med[t-21,pair])))
        liq.append([*x,*np.log1p(prior),*trend,np.sum(1/np.maximum(value,1)),(prior<=0).sum()])
        names=mat['subid'][t];weights=mat['subw'][t]
        support=(weights*(names==d)).sum(1)-(weights*(names==f)).sum(1)
        hist.append([np.std(support),np.mean(support),np.min(support),np.max(support),(support>0).mean(),mat['alpha'][t,3]])
    avg=lambda x:np.mean(x,axis=0)
    z=[*avg(risk),*avg(hist),np.sum(w[t]**2),np.sum(abs(np.sort(w[t])-np.sort(w[v]))),len(new),q[t,0]]
    return np.concatenate([avg(diff),avg(liq),z])
def treatment(e,g,fac):
    m=e['m'];book=load(P7/f'{m}_{g}_libro.npz');mat=load(R/f'{m}_{g}_H.npz')
    plan=read(m,g)['Z'];h,end,link,ss=propose(e,plan)
    fast,py,check=cover(e,g,fac);blank=np.full_like(ss,-1)
    y,o,mask=fast('c1',blank);verify(y,o,book['c1Z'],book['c1Zo'])
    A,O,C=fast('c1',ss);inventory(e,A,O)
    if g=='FULL':py('c1',ss,A,O)
    target=[];xs=[];changed=[]
    for t,b,(old,new) in zip(h,end,link):
        x=variables(e,plan,mat,t,old,new);xs.append(x)
        if t+11>=len(y):target.append(np.nan);changed.append(False);continue
        one=blank.copy();one[t:b]=ss[t:b];yy,oo,cc=fast('c1',one)
        np.testing.assert_array_equal(y[:t+2],yy[:t+2])
        assert (o[o['day']<t+1].tobytes()==oo[oo['day']<t+1].tobytes())
        target.append(1e4*np.log(yy[t+11]/y[t+11]));changed.append(cc[:,2:].any())
    x=np.array(xs);target=np.array(target);assert np.isfinite(x).all()
    np.savez_compressed(R/f'{m}_{g}_eventi.npz',h=h,end=end,swap=ss,x=x,y=target,usato=changed)
    avg=lambda sel:np.nanmean(target[sel]) if sel.any() else np.nan
    return dict(area=m,gruppo=g,proposte=len(h),mature=np.isfinite(target).sum(),con_presenza=sum(changed),diverse=(abs(target)>1.e-7).sum(),attesa_vince=(target>1.e-7).sum(),attesa_perde=(target< -1.e-7).sum(),media_pb=np.nanmean(target),mediana_pb=np.nanmedian(target))
if __name__=='__main__':
    fac=factories();rows=[];start=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            rows.append(treatment(e,g,fac))
            if g in ('FULL','15B'):print(rows[-1],round(time.time()-start,1),flush=True)
    z=save(rows,'eventi_tutti',True);save(z[z.gruppo=='FULL'],'eventi')
