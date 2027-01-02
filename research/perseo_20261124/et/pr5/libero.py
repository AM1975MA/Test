"""PR5N. Stessi segnali PR3. Esclusione dei volumi nel motore, non un tetto più alto."""
from base5 import *
sys.path.insert(0,'pr3')
import motore, multiprocessing as mp
from motore import change
from prova5 import diff
MODELLI=['G6B','RQK','RQ','K','Z','I150','pRQK','W','WB']
SCENARI=['n2','n1','l2','l1','v2','c2']
for i in [1,2]:
    S['n'+str(i)]=(i,1.,15,10)
    S['l'+str(i)]=(i,1.,0,0)
def audit5():
    # Nessun massimale numerico nel controllo per le aperture con prezzi osservati.
    a=inspect.getsource(verifica.conto)
    a=change(a,'    assert v.shape','''    fisso=float(sc[0]!='l')
    if sc[0] in 'nl':
        costo,scarto,parte=(.0015,.001,1.) if fisso else (0.,0.,1.)
        lib=np.broadcast_to(np.inf,p['op'].shape)
        p=dict(p,med=lib,vol=lib)
    assert v.shape''')
    a=change(a,'1.+np.abs(q*px)*costo','fisso+np.abs(q*px)*costo')
    a=change(a,'weights=1.+1.02','weights=fisso+1.02')
    exec(a,vars(verifica))
def mod(s,p):
    # Il flag fraction==1 attiva il bypass totale, non una partecipazione del 100%.
    s=change(s,'if(!obs[l])return 0.;','if(!obs[l])return 0.;if(fraction==1.)return q;')
    s=change(s,'med[row+j]>0&&pc[row+j]>0','(fraction==1.||med[row+j]>0)&&pc[row+j]>0')
    s=change(s,'double v=min(want,','double v=fraction==1.?want:min(want,')
    s=change(s,'double cash=10000','const double fix=rate>0?1.:0.;double cash=10000')
    for a,b in [('budget-requests.size()','budget-fix*requests.size()'),('budget-=1+','budget-=fix+'),('c[j]+(!qty.count(j))','c[j]+fix*(!qty.count(j))'),('fee=1.+abs','fee=fix+abs')]:
        s=change(s,a,b)
    p=change(p,'                past=med[k,j]','                if volume==1:return request\n                past=med[k,j]')
    p=change(p,'if not med[k,j]>0 or not pc','if (volume!=1 and not med[k,j]>0) or not pc')
    p=change(p,'num=min(want,floor(volume*med[k,j]))','num=want if volume==1 else min(want,floor(volume*med[k,j]))')
    p=change(p,'pending[j]=target[j];miss+=1','pending[j]=target[j];miss+=1;res.append((k,j,-wanted,-delta,obs[k,j]))')
    return s,p
def factory(k):
    src=inspect.getsource(motore.factory)
    src=change(src,"p=D/('k' if k else 'b')","src,py=mod(src,py)\n    p=Path('priv5')/('k5' if k else 'b5')")
    src=change(src,'b={};d=globals()',"""b={'res':RES};d=globals()""")
    d={**vars(motore),'mod':mod,'RES':RES}
    exec(src,d);return d['factory'](k)
def prepare5():
    a=inspect.getsource(motore.prepare)
    a=change(a,'    def test(sc,signal,z=B,py=False):','''    originale=j
    def test(sc,signal,z=B,py=False,alt=None,oscura=False):
        nonlocal j
        j=originale if alt is None else alt
        inp=getclosurevars(fast).nonlocals['inp']
        inp[13]=np.ascontiguousarray(j,'i')
        if oscura:
            assert sc[0] in 'nl'
            inp[5]=inp[7]=e['buio']
        else:inp[5],inp[7]=e['cmp'][5],e['cmp'][7]''')
    a=change(a,'        assert (np.bincount(ix','        if frac!=1:assert (np.bincount(ix')
    a=change(a,"o['fee'],1+abs","o['fee'],float(bp>0)+abs")
    a=change(a,'swap=plan)','swap=plan,fisso=float(bp>0))')
    d=vars(motore).copy();exec(a,d);return d['prepare']
RES=[]
def init():
    global PRE,F
    audit5();PRE=prepare5();F=[factory(k) for k in (False,True)]
def one(m,full):
    e=area(m);e['buio']=np.full_like(e['op'],np.nan);mo=e['mo']
    assert np.array_equal(e['days'][mo[:-1]].astype('datetime64[M]').astype(str),months)
    rows=[];times=[];evs=[];ar={};testi=[]
    if full:
        with np.load(Path('priv4')/(m+'_full.npz')) as ref:
            OLD={k:ref[k] for k in ref if k[:2] in ['v2','c2'] and k[2:].rstrip('o') in MODELLI}
        ar.update(mo=mo,days=e['days'])
    for g in (['FULL'] if full else G[1:]):
        fn,t,a,z,B=PRE(e,g,F[0]);fk=PRE(e,g,F[1])[0]
        W=load(file(e,g,'liq'))['alternative']
        I=plans(z)['I150']
        assert not t['Z'].any()
        for sc in (SCENARI if full else ['n2','n1']):
            dup={}
            for k in MODELLI:
                fc=fk if k.endswith('K') else fn
                sg=np.r_[False,t['RQ'][:-1]] if k.startswith('p') else t['RQ'] if k.startswith('RQ') else t['Z']
                q=z if k in ['Z','W'] else I if k=='I150' else B
                alt=W if k in ['W','WB'] else None
                RES.clear()
                y,o,c,err=fc(sc,sg,q,full,alt)
                if sc[0] in 'nl':
                    assert not any(u[-1] for u in RES)
                    if full:
                        yy,oo,*_=fc(sc,sg,q,False,alt,True)
                        verify(y,o,yy,oo)
                inc=len(RES)
                key=sc+k
                if full and key in OLD:verify(y,o,OLD[key],OLD[key+'o'])
                x=monthly(y,mo)
                if k=='G6B':base=x
                tam=hashlib.sha256(y.round(7).tobytes()).hexdigest()
                rec=dict(area=m,gruppo=g,sc=sc,mod=k,**metrics(y,mo),**trace(e,y,o),vs_G6B=perf(x-base),d22=perf(x[M22])-perf(base[M22]),d47=perf(x[M47])-perf(base[M47]),d13_rel=perf((x-base)[M13]),obiettivo=diff(x,base,base[M47].sum()),duplicato=dup.get(tam,''),err=err)
                assert abs((1+rec['r22']/100)*(1+rec['r47']/100)*(1+rec['r13']/100)*1.e4-y[-1])<1.e-6
                dup.setdefault(tam,k)
                if full:
                    rec.update(inc=inc,inc_prezzo=sum(not u[-1] for u in RES),precedente=int(key in OLD),oscurato=int(sc[0] in 'nl'))
                    ar[key]=y;ar[key+'o']=o;ar[key+'r']=x
                    for i,b in enumerate(months):times.append(dict(area=m,mod=k,sc=sc,mese=b,blocco=22 if M22[i] else 13 if M13[i] else 47,r=100*np.expm1(x[i])))
                    if m=='TR' and sc=='n2':
                        (U/'tc'/('n2'+k+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
                else:ar[sc+k+'r']=x;ar[sc+k]=y;ar[sc+k+'o']=o
                rows.append(rec)
        np.savez_compressed(U/(m+'_'+g+'_N.npz'),**ar)
        ar={}
    print(m,len(rows),flush=True)
    return rows,times
def main(full):
    init()
    with mp.get_context('fork').Pool(3) as pool:
        a=pool.starmap(one,[(m,full) for m in AREAS])
    tab=lambda i:pd.DataFrame(sum([x[i] for x in a],[]))
    df=tab(0)
    if full:
        save5(tab(1),'mesi_N',True)
        save5(df,'libero',True)
        for m in AREAS:save5(df[df.area==m],'senza_tetto_'+m)
    else:save5(df,'parti_N',True)
if __name__=='__main__':main(sys.argv[1]=='FULL')
