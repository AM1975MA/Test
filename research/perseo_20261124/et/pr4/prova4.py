from storia import *
import motore
MAIN=['W','WI','WB','WBK','RC','WRC']
MORE=['FB','FWB','FBK','FWBK']
TAGS=['G6B','RQK','K']+MAIN+MORE+['pRC','pWRC']
ALL4=MAIN+MORE
# Stesso motore del controllo PR3. Il registro extra non cambia il budget.
def build(k,gate):
    name=('K' if k else 'B')+str(gate)
    cfg=inspect.getsource(motore.factory)
    cfg=change(cfg,"p=D/('k' if k else 'b')","p=Path('priv4')/name\n    src,py=patch(src,py,gate)")
    cfg=change(cfg,"cnt=np.zeros((n,4));cnt[:,:2]=swap","cnt=np.zeros((n,10));cnt.ravel()[:n*4].reshape(n,4)[:,:2]=swap")
    cfg=change(cfg,"b={};d=globals().copy();exec(s,d);exec(py,b)","b={};d=globals().copy();s=change(s,'return y,out,cnt','return y,out,cnt.ravel()[:4*n].reshape(n,4),cnt.ravel()[4*n:].reshape(n,6)');exec(s,d);exec(py,b)")
    ctx={**vars(motore),'name':name,'gate':gate,'patch':patch}
    exec(cfg,ctx);return ctx['factory'](k)
def patch(s,p,gate):
    if gate:
        c='med[row+old]>0 && get(pos,old)<=floor(.01*med[row+old])'
        py='med[k,old]>0 and pos[old]<=floor(.01*med[k,old])'
        s=change(s,'old>=0 && pos.count(old)','old>=0 && pos.count(old) && '+('!' if gate==2 else '')+'('+c+')')
        p=change(p,'old>=0 and old in pos:', 'old>=0 and old in pos and '+('not ' if gate==2 else '')+'('+py+'):')
    s=change(s,'   auto seq=keys(target);','   double* stat=countlog+4*n+6*k;\n   auto seq=keys(target);')
    s=change(s,'      if(want>0){','''      if(want>0){stat[0]+=want*pc[row+j];''')
    s=change(s,'      }else delta=fill(j,want);','''      }else {delta=fill(j,want); if(want<0){stat[1]-=want*pc[row+j];stat[2]+=(delta-want)*pc[row+j];if(delta!=want)stat[3]++;}}''')
    s=change(s,'      if(delta==0)continue;','      if(want>0)stat[4]+=delta*pc[row+j];\n      if(delta==0)continue;')
    s=change(s,'      if(pos[j]>0){urgent.insert(j);pending[j]=0;}','      if(pos[j]>0){stat[5]++;urgent.insert(j);pending[j]=0;}')
    return s,p
def extended():
    body=inspect.getsource(motore.prepare)
    body=change(body,'def test(sc,signal,z=B,py=False):','def test(sc,signal,z=B,py=False,alt=None):\n        nonlocal j\n        j=original if alt is None else alt\n        getclosurevars(fast).nonlocals["inp"][13]=np.ascontiguousarray(j,"i")')
    body=change(body,'    def test(sc,','    original=j\n    def test(sc,')
    body=change(body,'        y,o,c=fast(sc,plan,z)','        if alt is not None:plan[alt!=original]=-1\n        y,o,c,stat=fast(sc,plan,z)')
    body=change(body,"return y,o,c,v['errore_max']","return y,o,c,v['errore_max'],stat")
    d=vars(motore).copy();exec(body,d);return d['prepare']
def setup(e,g,F):
    ext=extended()
    t,sg,a,z,B=ext(e,g,F['base'])
    test={key:ext(e,g,f)[0] for key,f in F.items() if key!='base'}
    test['base']=t
    ids=e['pp'][g+'_Z_ids'];w=e['pp'][g+'_Z_w']
    W=load(file(e,g,'liq'))['alternative']
    with np.load(f"sim26/{e['m']}/{g}_conti.npz") as f:fid=f['c1_F_ids']
    fi=np.where(w>0,fid,ids)
    fw=np.where(fi!=ids,fi,W)
    dup=(fw[:,0]==fw[:,1])&(w>0).all(1);fw[dup]=fi[dup]
    assert not ((fw[:,0]==fw[:,1])&(w>0).all(1)).any()
    def sim4(s,k,alt=None,py=False):
        gate='place' if k.startswith('p') else 'safe' if k.endswith('RC') else 'k' if k.endswith('K') else 'base'
        sig=sg['RQ'] if gate in ['place','safe'] or k=='RQK' else sg['Z']
        r=z if k=='W' else plans(z)['I150'] if k=='WI' else B
        if alt is None:
            if k.startswith('FW'):alt=fw
            elif k.startswith('F'):alt=fi
            elif 'W' in k:alt=W
        y,o,c,err,stat=test[gate](s,sig,r,py,alt)
        return y,o,c,err,stat
    return sim4,dict(W=W,fi=fi,fw=fw,ids=ids,w=w,q=B,h=a['h'],end=a['end'])
def info(e,y,o,stat):
    k=o['day'].astype(int);v=o['qty']*o['price']
    cash=10000-np.cumsum(np.bincount(k,weights=v+o['fee'],minlength=len(y)))
    assert cash.min()>-1e-6
    pre=np.r_[10000,cash[:-1]]
    assert np.isfinite(stat).all()
    return dict(cassa_pct=100*(pre/y).mean(),spese_pb=1e4*(o['fee']/y[k]).sum(),acq_prev=stat[:,0].sum(),acq_eseg=stat[:,4].sum(),
         vend_prev=stat[:,1].sum(),vend_residuo=stat[:,2].sum(),vend_parziali=int(stat[:,3].sum()),giorni_residuo=(stat[:,3]>0).sum(),
         stop_parziali=int(stat[:,5].sum()),giorni_doppio=((stat[:,2]>0)&(stat[:,0]>stat[:,4]+1.e-6)).sum(),
         vend_ratio=100*(1-stat[:,2].sum()/max(1.,stat[:,1].sum())))
def case(m,full):
    e=area(m);mo=e['mo'];rows=[];ms=[];ar={};riskrows=[]
    if full:
        market(e)
        if m=='TR':old=load(D/'TR_full.npz')
        ar.update(mo=mo,days=e['days'])
    for g in (['FULL'] if full else G[1:]):
        fn,p=setup(e,g,F)
        if full:
            w0,ev=assign(e,g,p['ids'],p['w'],plans(e['pp'][g+'_Z_q'])['Z'],load(file(e,g)))
            np.testing.assert_array_equal(w0,p['W']);ar.update(**p,events=ev)
        for s in SC:
            dup={}
            for k in TAGS:
                y,o,c,err,stat=fn(s,k,py=full)
                if full and m=='TR' and k in ('G6B','RQK','K'):verify(y,o,old[s+k],old[s+k+'o'])
                if k=='W' and s[0]!='v':
                    b=load(file(e,g,'liq'));verify(y,o,b[s+'W'],b[s+'Wo'])
                x=monthly(y,mo)
                if k=='G6B':base=y;z=x
                if k=='RQK':
                    rq=x
                    assert rows[-1]['mod']=='G6B'
                    rows[-1]['d47_rqk']=perf(z[M47])-perf(rq[M47])
                b=summary(e,s,g,k,y,o,base);tag=g+s+k
                for field in ('congiunto','strettamente'):b.pop(field)
                b.update(**score(x,z),**info(e,y,o,stat),errore=err,rinvii=sum(c[u:v,2:].any() for u,v in zip(p['h'],p['end'])))
                b['d47_rqk']=perf(x[M47])-perf(rq[M47]) if k!='G6B' else 0
                b['obiettivo']=int(b['passa2'] and b['d47_rqk']>1e-8)
                ident=hashlib.sha256(y.tobytes()+o.tobytes()).hexdigest()
                b['uguale']=dup.get(ident,'');dup.setdefault(ident,k)
                rows.append(b);ar[tag]=x
                if full:
                    ar[s+k]=y;ar[s+k+'o']=o;ar[s+k+'stat']=stat
                    ar[s+k+'rx']=np.flatnonzero([c[u:v,2:].any() for u,v in zip(p['h'],p['end'])])
                    for l in range(82):ms.append(dict(area=m,sc=s,mod=k,mese=months[l],blocco=22 if M22[l] else 13 if M13[l] else 47,r=100*np.expm1(x[l]),dlog_pb=1e4*(x[l]-z[l])))
                    if m=='TR' and s=='v2':
                        (U/'tc'/(s+k+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
                else:
                    ar[tag+'y']=y;ar[tag+'o']=o
        if not full:
            np.savez_compressed(U/f'{m}_{g}.npz',**ar);ar={}
    if full:np.savez_compressed(U/f'{m}_full.npz',**ar)
    print(m,len(rows),flush=True)
    return rows,ms
def builds():
    return dict(base=build(False,0),k=build(True,0),safe=build(True,1),place=build(True,2))
def main4(full):
    global F
    F=builds()
    with mp.get_context('fork').Pool(3) as pool:
        a=pool.starmap(case,[(m,full) for m in AREAS])
    rows=pd.DataFrame(sum([x[0] for x in a],[]))
    if full:
        save4(rows,'completi',True);save4(sum([x[1] for x in a],[]),'mesi',True)
        for m in AREAS:save4(rows[rows.area==m],m)
    else:save4(rows,'parti',True)
if __name__=='__main__':main4(sys.argv[1]=='FULL')
