"""PR3. Conti completi e prove di identità sui riferimenti originali."""
import sys,inspect,subprocess,hashlib,json
sys.path.insert(0,'pr2')
from base import *
from rapido import ct,P
OUT=Path('pr3/out')
D=Path('private/pr3')
def csv(rows,name,priv=False):
    pd.DataFrame(rows).to_csv((D if priv else OUT)/(name+'.csv'),index=False,float_format='%.12g')
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def factory(k):
    src=Path('g8priv/cambio.cpp').read_text()
    py=Path('gpriv/rep/f13/motore.py').read_text()
    py=change(py,'quote=None,bm=None):','quote=None,bm=None,swap=None):')
    py=change(py,'            tar={}\n','            tar={};hold=set()\n')
    py=change(py,'j=int(ids[h,i]); x=w[h,i]','j=int(ids[h,i]); x=w[h,i];old=int(swap[h,i])\n                if old>=0 and old in pos:j=old;hold.add(old)')
    py=change(py,'            memo.clear()\n','            for j in hold:\n                if j in target:target[j]=min(target[j],pos[j])\n            memo.clear()\n')
    if k:
        src=change(src,'   memo.clear();\n   for(int j:keys(target))','   for(auto &p:target){double cur=get(pos,p.first);if(cur>0&&p.second>cur&&(p.second-cur)*pc[row+p.first]<1./.0015)p.second=cur;}\n   memo.clear();\n   for(int j:keys(target))')
        py=change(py,'            memo.clear()\n','            for j in target:\n                if 0<pos.get(j,0)<target[j] and (target[j]-pos[j])*pc[k,j]<1/.0015:target[j]=pos[j]\n            memo.clear()\n')
    p=D/('k' if k else 'b')
    p.with_suffix('.cpp').write_text(src)
    p.with_suffix('.py').write_text(py)
    subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(p)+'.cpp','-o',str(p)+'.so'],check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'",f"Path('{p}.so')")
    s=change(s,'def fast(sc,quote=q,band=.01):','def fast(sc,swap,quote=q,band=.01):')
    s=change(s,'cnt=np.zeros(n)','cnt=np.zeros((n,4));cnt[:,:2]=swap')
    b={};d=globals().copy();exec(s,d);exec(py,b)
    return d['compiled'],b['prepara']
def prepare(e,g,f):
    m=e['m'];fast,audit,j,w,q,*_=f[0](e,g);b=getclosurevars(audit).nonlocals
    B=plans(q)['G6B']
    ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
    a=load(Path('g8priv')/f'{m}_{g}_eventi.npz')
    t=load(Path('g9priv')/f'{m}_{g}_stime.npz')
    assert (a['end']-a['h']).max()<=5 and (a['end'][:-1]<=a['h'][1:]).all()
    signals={l:t[l]>0 for l in ['Z','RQ','F','G9']}
    assert np.array_equal(signals['F'],signals['RQ']&signals['G9'])
    def test(sc,signal,z=B,py=False):
        plan=np.full_like(a['swap'],-1)
        for u,v,active in zip(a['h'],a['end'],signal):
            if active:plan[u:v]=a['swap'][u:v]
        y,o,c=fast(sc,plan,z)
        lag,frac,bp,slip=S[sc];i=o['id'].astype(int);d=o['day'].astype(int)
        assert np.isfinite(y).all() and y.min()>0 and y[0]==10000
        assert e['ok'][d,i].all()
        _,ix=np.unique(d*e['op'].shape[1]+i,return_inverse=True)
        assert (np.bincount(ix,weights=abs(o['qty']))[ix]<=np.floor(frac*np.minimum(e['vol'][d,i],e['med'][d,i]))).all()
        assert not ((o['qty']>0)&((plan[d-lag]==i[:,None])&(c[d-lag,2:]>0)).any(1)).any()
        np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
        real=np.where(c[:,2:]>0,plan,j)
        v=verifica.conto(e,sc,0,real,w,z,b['br'],b['cp'],b['dist'],y,o)
        assert v['errore_max']<1e-6
        if py:
            fn=f[1](e,ar,e['vol'])
            r=fn(m,j,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=z,bm=int(e['bm']),swap=plan)
            verify(y,o,*r[:2])
        return y,o,c,v['errore_max']
    return test,signals,a,q,B
def checks():
    f=factory(False);rows=[]
    p=pd.read_csv('pr2/out/riferimenti.csv').query("mod=='G6B'").set_index(['area','sc'])
    for m in AREAS:
        e=area(m);g='FULL';r=load(Path('g9priv')/f'{m}_conto.npz')
        test,t,a,q,B=prepare(e,g,f)
        orig=sim(e,g)[0]
        for sc in SC:
            for tag in ['Z','RQ','F','G9','G6B']:
                base=tag=='G6B'
                y,o,c,err=test(sc,t['Z'] if base else t[tag],B if base else q,True)
                if base:
                    yy,oo=orig(sc,B)
                    s=p.loc[m,sc];x=monthly(y,e['mo'])
                    np.testing.assert_allclose([perf(x[M22]),perf(x[M47]),perf(x[M13]),y[-1],len(o)],[s.r22,s.r47,s.r13,s.saldo,s.ordini],rtol=1e-10,atol=1e-8)
                else:yy,oo=r[sc+tag],r[sc+tag+'o']
                verify(y,o,yy,oo)
                rows.append(dict(area=m,sc=sc,rif=tag,saldo=y[-1],ordini=len(o),errore_percorso=abs(y-yy).max(),errore_conto=err))
        print(m,len(rows),flush=True)
    csv(rows,'controlli')
if __name__=='__main__':checks()
