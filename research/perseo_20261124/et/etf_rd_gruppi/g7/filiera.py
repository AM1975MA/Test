"""G7A. Piani giornalieri ricostruiti utilizzando solo i componenti effettivamente richiesti."""
import sys,io,zipfile
sys.path.insert(0,'g6')
from livello import *
sys.path.insert(0,'g7priv/f13')
from criteri import utilita,eta,tempo,mature
import segnali as f13
P7=Path('g7priv')
BASE=['I','H','T','F','Z','I150','B']
def out(tab,k,pr=False):
    a=pd.DataFrame(tab);a.to_csv((P7 if pr else Path('g7'))/(k+'.csv'),float_format='%.12g',index=False)
    return a
def grab(path,name):
    with zipfile.ZipFile(path) as a:return np.load(io.BytesIO(a.read(name)))
def check_np(a,b):
    assert set(a)==set(b)
    for k in a:np.testing.assert_array_equal(a[k],b[k],err_msg=k)
def history(m):
    a=P7/'fonti/ETF'
    prev={'3':np.load(P7/f'sim3/{m}_nav.npz'),'8':np.load(P7/f'sim8/{m}_nav.npz'),
          '9':np.load(P7/f'sim9/{m}_piani.npz'),'10':np.load(P7/f'sim10/{m}_piani.npz')}
    for r in ['11','12']:
        for t in ['piani','nav','ordini']:prev[r+t]=grab(a/f'Perseo_F{r}.zip',f'sim{r}/{m}_{t}.npz')
    prev['week']=pd.read_csv(P7/f'sim11/{m}_settimane.csv')
    return prev
def engine(e,g):
    fast,audit,ids,w,q,*_=compiled(e,g)
    inp=getclosurevars(fast).nonlocals['inp'];b=getclosurevars(audit).nonlocals
    def run(x,sc='c1',check=False,py=False):
        j,v,z=x
        inp[13]=np.ascontiguousarray(j,'i');inp[14]=np.ascontiguousarray(v,float)
        assert j.shape==v.shape==z.shape==ids.shape
        y,o,c=fast(sc,np.ascontiguousarray(z,float))
        if py:
            lag,f,bp,slip=S[sc]
            ref=e['sim'](e['m'],j,v,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=f,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=z,bm=int(e['bm']))
            verify(y,o,*ref[:2])
        if check:
            u=verifica.conto(e,sc,0,j,v,z,b['br'],b['cp'],b['dist'],y,o)
            return y,o,u
        return y
    return run
def sel(plans,which,month):
    return tuple(np.stack(v,axis=1)[np.arange(len(month)),which[month]] for v in zip(*plans))
def vote(paths,H,mo,regime=None,stall=None,initial=0):
    rewards=np.stack([utilita(v,H,mo) for v in paths],axis=1)
    ans=[]
    for t,b in enumerate(mo[:-1]):
        k=mature(t,mo,b,initial)
        if regime is None and stall is None:k=k[-12:]
        if len(k):assert mo[k[-1]+1]<=b-5
        if regime is not None and len(k)<12:ans.append(1);continue
        if stall is not None and (len(k)<12 or not stall[t]):ans.append(0);continue
        if len(k)<6:ans.append(0);continue
        w=tempo(k)
        if regime is not None:w*=np.exp2(-(regime[k]!=regime[t]).sum(1));w/=w.sum()
        if stall is not None:w*=1.+stall[k];w/=w.sum()
        s=w@rewards[k];ans.append(np.flatnonzero(s>=s.max()-1.e-12)[0])
    return np.array(ans)
def partial(j,w,z,i,nc,mode):
    f=j.copy();u=w.copy();p=j.copy()
    for r,(a,b) in enumerate(zip(z['h'],np.r_[z['h'][1:],len(j)])):
        l,h=z['ends'][r:r+2];scores=np.full(nc+2,np.nan)
        scores[z['ids'][l:h]]=z['score'][l:h,i]
        fst,snd=z['coppie'][r,i];f[a:b]=[fst,snd];u[a:b]=.5
        dates=np.arange(a,b);slot=(w[dates,0]>=w[dates,1]).astype(int)
        ok=(w[dates].min(1)>0)&(j[dates]!=fst).all(1)&(scores[fst]>scores[j[dates,slot]])
        if mode==9:ok&=slot==1
        p[dates[ok],slot[ok]]=fst
    return f,u,p
def chain(e,g,prev,summary):
    m=e['m'];mo=e['mo'];n,N=e['op'].shape;bm=int(e['bm']);days=e['days']
    cal=np.arange(n);month=np.minimum(81,np.searchsorted(mo,cal,side='right')-1)
    short=e['prev'][g+'_ids'];w=e['prev'][g+'_w'];j=np.r_[e['prev']['ix'],N,N+1][short].astype(int)
    q=np.tile([1.,0.],(n,1));H=(j,w,q);I=(j,w,q[:,::-1].copy())
    run=engine(e,g);h=run(H);index=run(I)
    for name,y in [('H',h),('I',index)]:np.testing.assert_array_equal(y,prev['3'][key(g,'c1',name)])
    same=lambda a,b:np.testing.assert_array_equal(a,b,err_msg=m+' '+g)
    def checkplan(ref,tag,plan):
        for k,r in zip(('ids','w','q'),plan):same(r,prev[ref][g+'_'+tag+'_'+k])
    old=load(P7/f'fresh8/{m}_{g}_fit.npz');check_np(old,load(P7/f'sim8/{m}_{g}_fit.npz'))
    for i,tag in enumerate('RD'):
        f,u,p=partial(j,w,old,i,N,8)
        for k,pl in [(tag,(f,u,q)),('H'+tag,(p,w,q))]:same(run(pl),prev['8'][key(g,'c1',k)])
    z=load(P7/f'sim9/{m}_{g}_fit.npz')
    score=partial(j,w,z,0,N,9)[2]
    ages=np.r_[0,eta(h)[mo[1:82]-1]];stall=ages>=63
    mk=np.full(82,np.nan);adv=mk.copy()
    for t,b in enumerate(mo[:-1]):
        v=b-1;u=v-63
        if u<0:continue
        def ret(a):
            if not (e['ok'][u,a] and e['ok'][v,a]):return np.nan
            return (e['op'][v,a]+e['div'][u+1:v+1,a].sum())/e['op'][u,a]-1
        mk[t]=ret(bm);mask=w[b]>0
        if mask.any():adv[t]=np.average([ret(a) for a in j[b,mask]],weights=w[b,mask])-mk[t]
    L=(mk>0)&(adv<=1.e-12);ql=np.c_[1-.5*L,.5*L];qq=ql.copy();qq[stall&(mk<=0)]=[.5,0]
    options=[H,(j,w,ql[month]),(np.where(stall[month,None],score,j),w,q),(j,w,qq[month])]
    ym=[run(x) for x in options];same(ym[1],prev['3'][key(g,'c1','L')])
    regime=np.c_[stall,mk>0,L]
    v9=vote(ym,h,mo,regime);Z9=sel(options,v9,month);checkplan('9','Z',Z9)
    j,w,q=Z9;sig=np.zeros(82,bool)
    for t,b in enumerate(mo[:-1]):
        v=b-1
        if v>=63:sig[t]=index[v]>index[v-63] and all(h[v]/h[v-k]<index[v]/index[v-k] for k in [63,21])
    use=(sig&(q[mo[:-1]].sum(1)==1))[month];jq=q.copy()
    jq[use,1]=np.where(q[use,1]==0,.5,.75);jq[use,0]=1-jq[use,1]
    checkplan('10','J',(j,w,jq))
    tab=prev['week'];wk=tab[tab.gruppo==g]
    sr=np.zeros(n);sr[wk.h]=wk.rientro1
    qt=jq.copy()
    for a,b in zip(mo,mo[1:]):
        if not jq[a,1]:continue
        assert np.all(jq[a:b]==jq[a])
        d=np.minimum(jq[a,1],.25*np.cumsum(sr[a:b]))
        qt[a:b,0]+=d;qt[a:b,1]-=d
    T=(j,w,qt);checkplan('11piani','T',T);ty=run(T);same(ty,prev['11nav'][key(g,'c1','T')])
    z=load(P7/f'sim12/{m}_{g}_fit.npz')
    with grab(P7/'fonti/ETF/Perseo_F12.zip',f'sim12/{m}_{g}_fit.npz') as ref:check_np(z,ref)
    row=np.searchsorted(z['h'],cal,side='right')-1;valid=(row[:,None]>=0)&(w>0)&(j<N)
    pool=[(np.where(valid,z['coppie'][row.clip(min=0),i],j),w,qt) for i in [3,5,6,7,8,9]]
    yp=[run(k) for k in pool];init=int(z['t'][0]);win=vote(yp,h,mo,initial=init)
    M=sel(pool,win,month);idx=stall[month]
    O=sel([T,M],stall.astype(int),month)
    ju=j.copy();ok=idx&valid[:,1]&(~valid[:,0]|(j[:,0]!=M[0][:,1]));ju[ok,1]=M[0][ok,1]
    U=(ju,w,qt)
    firm=np.array([b>=64 and index[b-1]/index[b-64]>max(1.,h[b-1]/h[b-64]) for b in mo[:-1]])
    yq=qt.copy();yq[idx&firm[month]&(qt.sum(1)==1)&(qt[:,1]<.75)]+=np.array([-.25,.25])
    Y=(j,w,yq);options=[T,U,O,Y]
    for name,x in zip(['M','U','O','Y'],[M,U,O,Y]):checkplan('12piani',name,x)
    yy=[run(k) for k in options];win2=vote(yy,h,mo,stall=stall);F=sel(options,win2,month);checkplan('12piani','F',F)
    mf,wf=[f13.fit(days,h,ty,index,v) for v in [False,True]]
    with grab('data/ETF/Perseo_F13.zip',f'sim13/{m}_{g}_fit.npz') as ref:
        for t,u in zip(['m_','w_'],[mf,wf]):
            for k,v in u.items():same(v,ref[t+k])
    flags,yes=f13.flags(mf,wf,mo);r=wf['h'];yes&=(h[r-1]>h[r-6])&(h[r-1]>h[r-22])&(wf['x'][:,10]==1)
    stop=np.full(82,n,int);np.minimum.at(stop,month[r[yes]],r[yes])
    zq=F[2].copy();add=(zq.sum(1)==1)&(zq[:,1]<.75)&flags['C'][month]&(cal<stop[month])
    zq[add]+=np.array([-.25,.25]);Z=(j,w,zq)
    for k,a in zip(['ids','w','q'],Z):same(e['pp'][g+'_Z_'+k],a)
    if g=='FULL':
        for k in [36,48,72]:
            end=mo[k]
            same(vote(ym,h,mo[:k+1],regime),v9[:k]);same(vote(yp,h,mo[:k+1],initial=init),win[:k]);same(vote(yy,h,mo[:k+1],stall=stall),win2[:k])
            for t,full in zip([False,True],[mf,wf]):
                z0=f13.fit(days[:end+1],h[:end+1],ty[:end+1],index[:end+1],t)
                for name,val in z0.items():same(val,full[name][:len(val)])
    obj=dict(I=I,H=H,T=T,F=F,Z=Z)
    alt,_=mix(zq)
    for t in ['I150','B']:obj[t]=j,w,alt[t]
    for pair,a,b in [('H_T',H,T),('T_F',T,F),('F_Z',F,Z),('T_Z',T,Z),('Z_I150',Z,obj['I150']),('I150_B',obj['I150'],obj['B'])]:
        dn=np.any((a[0]!=b[0])&((a[1]>0)|(b[1]>0)),axis=1);dw=np.any(a[1]!=b[1],axis=1);dq=np.any(a[2]!=b[2],axis=1)
        ix=np.flatnonzero(dn|dw|dq)
        summary.append(dict(area=m,gruppo=g,confronto=pair,sedute=n,nomi=dn.sum(),pesi=dw.sum(),quote=dq.sum(),totale=len(ix),prima=str(days[ix[0]])[:10] if len(ix) else '',differenze_archivio=0))
    np.savez(P7/f'{m}_{g}_piani.npz',**{tag+k:v for tag,x in obj.items() for k,v in zip('jwq',x)},v9=v9,v12=win,v12f=win2,aggiunta=add)
    return obj
def read(m,g):
    a=load(P7/f'{m}_{g}_piani.npz');return {t:tuple(a[t+k] for k in 'jwq') for t in BASE}
if __name__=='__main__':
    data=[];t=time.time()
    for m in AREAS:
        e=area(m);prev=history(m)
        for g in G:
            chain(e,g,prev,data);print(m,g,round(time.time()-t,1),flush=True)
        for x in prev.values():
            if hasattr(x,'close'):x.close()
    d=out(data,'catena_tutta',True);out(d[d.gruppo=='FULL'],'catena')
    out(d.groupby(['area','confronto'],as_index=False).agg(universi=('gruppo','size'),nomi=('nomi','sum'),pesi=('pesi','sum'),quote=('quote','sum'),totale=('totale','sum'),errori=('differenze_archivio','sum')),'catena_sintesi')
