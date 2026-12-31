"""G5E. Trasferimenti di uguale entità dall'attivo verso la cassa o l'indice."""
from indice import *
LEVELS=['050','100','150','tutto']
EKEYS=['A0','Z','C100','C050','I050','C150','I150','Ctutto','Itutto']
def eplans(q):
    s=q.sum(1);b=q[:,1];empty=np.zeros_like(b)
    r={'A0':np.column_stack([s,empty])}
    for l,x in zip(LEVELS,[b*.5,b,np.minimum(s,b*1.5),s*(b>0)]):
        r['C'+l]=np.column_stack([s-x,empty]);r['Z' if l=='100' else 'I'+l]=np.column_stack([s-x,x])
    np.testing.assert_array_equal(q,r['Z'])
    for k,x in r.items():
        assert x.min()>=0 and (x.sum(1)<=s).all()
        np.testing.assert_array_equal(x[b==0],q[b==0])
    return r
def nominal(e,ids,w,q,g,obs):
    m=e['m'];bm=int(e['bm']);mo=e['mo'];n,N=e['op'].shape
    for lag in (1,2):
        t=np.arange(n-lag-1);t=t[q[t,1]>0];j=ids[t].clip(max=N-1);k=t+lag
        valid=e['ok'][k,bm]&e['ok'][k+1,bm]&((w[t]==0)|(e['ok'][k[:,None],j]&e['ok'][k[:,None]+1,j])).all(1)&(w[t].sum(1)>0)
        ai=np.expm1(e['r'][k[:,None]+1,j]);active=(np.nan_to_num(ai)*w[t]).sum(1);bmret=np.expm1(e['r'][k+1,bm])
        month=np.searchsorted(mo,k,side='right')-1
        for per,mask in MASK.items():
            if per not in ('intero','ord22','forti','altri69','triennio','prima24'):continue
            u=mask[month];v=u&valid
            nominal=.95*1e4*q[t[v],1]
            obs.append(dict(area=m,gruppo=g,lag=lag,periodo=per,sedute=v.sum(),escluse=(u&~v).sum(),
                riduzione_pb=-nominal@active[v],indice_pb=nominal@bmret[v],totale_pb=nominal@(bmret[v]-active[v])))
def erun(e,g,chk,obs):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,h,end=compiled(e,g)
    b=getclosurevars(audit).nonlocals
    nominal(e,ids,w,q,g,obs);ref=load(T/f'{m}_{g}_G5C.npz');a={}
    for tag,qq in eplans(q).items():
        for sc,(lag,frac,bp,slip) in S.items():
            y,o,c=fast(sc,qq)
            if tag in ('Z','A0'):verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
            if full:
                yy,oo,*_=e['sim'](m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']))
                verify(y,o,yy,oo)
            u=verifica.conto(e,sc,0,ids,w,qq,b['br'],b['cp'],b['dist'],y,o)
            chk.append(dict(area=m,gruppo=g,regola=tag,scenario=sc,secondo=int(full),**{x:u[x] for x in ['saldi','ordini','errore_max','cassa_min','margine_min','max_titoli','oltre_due']}))
            a[sc+tag]=y;a[sc+tag+'o']=o
    np.savez(T/f'{m}_{g}_G5E.npz',**a)
    print(m,g,flush=True)
def main():
    chk=[];obs=[]
    for m in AREAS:
        e=area(m);market(e)
        for g in G:erun(e,g,chk,obs)
    c=write5(chk,'auditE_completo',True)
    p=write5(obs,'nominali_tutti',True);write5(p[p.gruppo=='FULL'],'nominali')
    assert len(c)==93*9*4
    write5(c.groupby(['area','regola'],as_index=False).agg(conti=('scenario','size'),saldi=('saldi','sum'),righe=('ordini','sum'),errore=('errore_max','max'),cassa=('cassa_min','min'),margine=('margine_min','min'),repliche=('secondo','sum')),'auditE')
if __name__=='__main__':main()
