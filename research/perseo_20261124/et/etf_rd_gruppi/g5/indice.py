"""G5C e D. Effetto della ripartizione tra parte attiva e indice a massa corrente."""
from effetti import *
TAGS=['Z','A0','F25','H','R5','L5','H5','R21','L21','H21']
def weights(q,mo):
    s=q.sum(1)
    assert set(s)<={1.,.5} and q.min()>=0 and q.max()<=1
    v=q[:,1]/s;n=len(q)
    def mix(b):
        ar=np.column_stack([s*(1.-b),s*b])
        np.testing.assert_array_equal(ar.sum(1),s);return ar
    x=np.arange(n);month=np.searchsorted(mo,x,side='right')-1;first=mo[month]
    mean=np.r_[0,np.cumsum(v)][first]/np.maximum(1,first)
    r=dict(Z=q,A0=mix(np.zeros_like(v)),F25=mix(np.full_like(v,.25)),H=mix(mean))
    for d in DELAYS:
        p=np.where(x<d,x,x-d);lag=v[p];a=str(d)
        r['R'+a]=mix(lag);r['L'+a]=mix(np.minimum(v,lag));r['H'+a]=mix(np.maximum(v,lag));r['Q'+a]=q[p]
        np.testing.assert_array_equal(r['H'+a]+r['L'+a],r['R'+a]+q)
        if min(s)==1:np.testing.assert_array_equal(r['Q'+a],r['R'+a])
    return r
def frictionless(e,ids,w,plans,g,obs):
    m=e['m'];bm=int(e['bm']);mo=e['mo'];n,N=e['op'].shape
    for lag in (1,2):
        t=np.arange(n-lag-1);j=ids[t].clip(max=N-1);k=t+lag
        ok=e['ok'][k]&e['ok'][k+1]
        active=(w[t].sum(1)>0)
        valid=ok[:,bm]&np.all(ok[t[:,None],j]|(w[t]==0),axis=1)&active
        ar=np.nan_to_num(e['r'][k+1],nan=0.)
        ai=np.expm1(ar[t[:,None],j]);ret=np.expm1(ar[:,bm])-(ai*w[t]).sum(1)
        month=np.searchsorted(mo,k,side='right')-1
        for d in DELAYS:
            diff=plans['Z'][t,1]-plans['R'+str(d)][t,1];gross=.95*diff*ret*1e4
            for per,mask in MASK.items():
                if per not in ('intero','ord22','forti','altri69','triennio','prima24'):continue
                for sx,tag in [(1,'verso_indice'),(-1,'verso_attivi')]:
                    sel=(sx*diff>0)&mask[month];x=gross[sel&valid]
                    obs.append(dict(area=m,gruppo=g,lag=lag,ritardo=d,effetto=tag,periodo=per,sedute=len(x),mancanti=(sel&active&~valid).sum(),
                        senza_piano=(sel&~active).sum(),positivi=(x>0).sum(),somma_pb=x.sum(),media_pb=x.mean() if len(x) else np.nan))
def run(e,g,engine,second,chk,diag,obs):
    m=e['m'];full=g=='FULL';mo=e['mo']
    fast,audit,ids,w,q,h,end=engine(e,g);arg=getclosurevars(fast).nonlocals['inp']
    b=getclosurevars(audit).nonlocals
    plans=weights(q,mo);ref=readB(m,g)
    if full:
        assert q.sum(1).min()==1
        for i in [24,36,48,60,72]:
            k=mo[i];u=weights(q[:k],mo[:i])
            for t in plans:np.testing.assert_array_equal(u[t],plans[t][:k])
    frictionless(e,ids,w,plans,g,obs)
    a={};memo={}
    for tag,qq in plans.items():
        diag.append(dict(area=m,gruppo=g,regola=tag,quota_indice_media=100*qq[:,1].mean(),cassa=(q.sum(1)<1).sum(),
             giorni_indice=(qq[:,1]>0).sum(),cambi=(np.diff(qq[:,1])!=0).sum(),incroci=(((ids==int(e['bm']))&(w>0)).any(1)&(qq[:,1]>0)).sum()))
        for sc,(lag,frac,bp,slip) in S.items():
            y,o,c=fast(sc,np.ascontiguousarray(qq))
            if tag in ('Z','Q5','Q21'):verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
            if full:
                yy,oo,*_=second(m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']))
                verify(y,o,yy,oo)
            u=verifica.conto(e,sc,0,ids,w,qq,b['br'],b['cp'],b['dist'],y,o)
            chk.append(dict(area=m,gruppo=g,regola=tag,scenario=sc,secondo=int(full),**{x:u[x] for x in ['saldi','ordini','errore_max','cassa_min','margine_min','max_titoli','oltre_due']}))
            if tag in TAGS:a[sc+tag]=y;a[sc+tag+'o']=o
    np.savez(T/f'{m}_{g}_G5C.npz',**a)
    print(m,g,flush=True)
def main():
    chk=[];diag=[];obs=[]
    for m in AREAS:
        e=area(m);market(e)
        for g in G:run(e,g,compiled,e['sim'],chk,diag,obs)
    c=write5(chk,'auditC_completo',True)
    p=write5(diag,'variazioniC_tutte',True)
    write5(p[p.gruppo=='FULL'],'variazioniC')
    j=write5(obs,'teorico_tutti',True);write5(j[j.gruppo=='FULL'],'teorico')
    assert len(c)==93*12*4
    write5(c.groupby(['area','regola'],as_index=False).agg(conti=('scenario','size'),saldi=('saldi','sum'),righe=('ordini','sum'),errore=('errore_max','max'),cassa=('cassa_min','min'),margine=('margine_min','min'),repliche=('secondo','sum')),'auditC')
if __name__=='__main__':main()
