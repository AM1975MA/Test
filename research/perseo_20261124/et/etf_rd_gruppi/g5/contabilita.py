"""G5. Quattro linee attive possibili. Conto unico in quote intere."""
import sys,subprocess
sys.path.insert(0,'g4')
from attribuzione import *
from concentrazione import metric
T=Path('g5priv')
VAR=['Z','W','P25','P50','P75','U','B','C','D']
AREAS=['TR','USA','EU']
def write5(rows,name,priv=False):
    df=pd.DataFrame(rows)
    df.to_csv((T if priv else Path('g5'))/(name+'.csv'),float_format='%.12g',index=False)
    return df
def change(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b)
def factory5():
    s=change(Path('g3/rapido.cpp').read_text(),'for(int i=0;i<2;i++){int j=ids[2*h+i];double x=w[2*h+i];','for(int i=0;i<4;i++){int j=ids[4*h+i];double x=w[4*h+i];')
    (T/'quattro.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g5priv/quattro.cpp -o g5priv/quattro.so'.split(),check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'","T/'quattro.so'")
    s=change(s,'ar=inp+[','assert inp[13].shape==inp[14].shape==(n,4) and inp[13].dtype==np.int32 and inp[14].dtype==float\n        ar=inp+[')
    d=globals().copy();exec(s,d);return d['compiled']
def check_engine(e):
    s=Path('gpriv/rep/f13/motore.py').read_text()
    s=change(s,'assert ids.shape==w.shape==(n,2)','assert ids.shape==w.shape==(n,4)')
    s=change(s,'for i in (0,1):','for i in range(4):')
    d={};exec(s,d)
    ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if e['m']=='TR' else None,)
    return d['prepara'](e,ar,e['vol'])
def amounts(e,events):
    t,j=events[:,:2].T.astype(int)
    px=e['op'][t-1,j]
    assert (t>=64).all() and (px>0).all() and e['ok'][t-1,j].all()
    Q=np.floor(events[:,2]/px); ix=t[:,None]+np.arange(-5,0)
    liq=np.minimum(e['vol'][ix,j[:,None]],e['med'][ix,j[:,None]])
    k=np.where((liq>0)&e['ok'][ix,j[:,None]],np.floor(.01*liq),0).sum(1)
    return Q,k
def fractions(e,a):
    ev=a['ev'];q,k=amounts(e,ev)
    d=np.maximum(0,1-np.divide(k,q,out=np.ones_like(q),where=q>0))
    u=np.clip(1-ev[:,3]/ev[:,2],0,1)
    return dict(Z=np.zeros_like(d),W=np.ones_like(d),P25=np.full_like(d,.25),P50=np.full_like(d,.5),P75=np.full_like(d,.75),U=u,B=(q>k).astype(float),D=d,C=d)
def plan(ids,w,a,new,r,cash=False):
    assert (r>=0).all() and (r<=1).all()
    scale=np.r_[r,0.][a['label']]
    assert scale.shape==w.shape and (scale[ids==new]==0).all()
    j=np.column_stack([ids,new]);wt=np.column_stack([w*(1-scale),np.zeros_like(w) if cash else w*scale])
    assert wt.min()>=0 and np.max(wt.sum(1))<=1+1.e-10
    if not cash:np.testing.assert_allclose(wt.sum(1),w.sum(1),atol=1.e-12,rtol=0)
    return j,wt
def run5(e,g,f,second,chk,proposals):
    m=e['m'];full=g=='FULL';mo=e['mo']
    fast,audit,ids,w,q,h,end=f(e,g);arg=getclosurevars(fast).nonlocals['inp']
    base=load(file(e,g));origin=load(file(e,g,'liq'))
    new,ev=assign(e,g,ids,w,q,base)
    np.testing.assert_array_equal(new,origin['alternative'])
    np.testing.assert_allclose(ev,origin['eventi'],atol=1e-10,rtol=1.e-10,equal_nan=True)
    ev=ev[ev[:,6]>=0];label=mask_events(ids,new,ev)
    a=dict(ev=ev,label=label)
    F=fractions(e,a);Q,K=amounts(e,ev)
    b=getclosurevars(audit).nonlocals
    if full:
        for i in [24,36,48,60,72]:
            k=mo[i];u={t:e[t][:k] for t in ('days','op','med','ok','r','cnt','vol')}
            short,events=assign(dict(e,**u),g,ids[:k],w[:k],q[:k],base)
            np.testing.assert_array_equal(short,new[:k])
            sub=events[events[:,6]>=0];np.testing.assert_array_equal(sub,ev[ev[:,0]<k])
            for tag,v in fractions(u,dict(ev=sub)).items():np.testing.assert_array_equal(v,F[tag][:len(v)])
    for tag in VAR:
        r=F[tag];a['quota_'+tag]=r
        jj,ww=plan(ids,w,a,new,r,tag=='C')
        arg[13]=np.ascontiguousarray(jj,'i');arg[14]=np.ascontiguousarray(ww,float)
        proposals.append(dict(area=m,gruppo=g,regola=tag,occasioni=len(ev),interventi=(r>0).sum(),divisi=((r>0)&(r<1)&(tag!='C')).sum(),trasferiti=((r==1)&(tag!='C')).sum(),quota_media=100*r.mean() if len(r) else np.nan,quota_valore=100*r@ev[:,2]/ev[:,2].sum() if len(r) else np.nan,massimo_attivi=(ww>0).sum(1).max()))
        for sc,(lag,frac,bp,slip) in S.items():
            y,o,c=fast(sc)
            if tag=='Z':verify(y,o,e['ref'][key(g,sc,'Z')],e['orders'][key(g,sc,'Z')])
            if tag=='W':verify(y,o,origin[sc+'W'],origin[sc+'Wo'])
            if full:
                yy,oo,*_=second(m,jj,ww,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=q,bm=int(e['bm']))
                verify(y,o,yy,oo)
            u=verifica.conto(e,sc,0,jj,ww,q,b['br'],b['cp'],b['dist'],y,o)
            chk.append(dict(area=m,gruppo=g,regola=tag,scenario=sc,secondo=int(full),**{key1:u[key1] for key1 in ['saldi','ordini','errore_max','cassa_min','margine_min','max_titoli','oltre_due']}))
            a[sc+tag]=y;a[sc+tag+'o']=o
    np.savez(T/f'{m}_{g}_G5.npz',**a)
    print(m,g,len(ev),np.count_nonzero(F['D']),flush=True)
def main():
    f=factory5();chk=[];proposals=[]
    for m in AREAS:
        e=area(m);market(e);second=check_engine(e)
        for g in G:run5(e,g,f,second,chk,proposals)
    c=write5(chk,'audit_completo',True)
    p=write5(proposals,'quote_tutte',True)
    write5(p[p.gruppo=='FULL'],'quote')
    assert len(c)==93*9*4
    write5(c.groupby(['area','regola'],as_index=False).agg(conti=('scenario','size'),saldi=('saldi','sum'),righe=('ordini','sum'),errore=('errore_max','max'),cassa=('cassa_min','min'),margine=('margine_min','min'),repliche=('secondo','sum')),'audit')
if __name__=='__main__':main()
