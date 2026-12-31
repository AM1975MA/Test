"""G5F. Isolare i tre livelli di Z e rimuovere episodi con ricalcolo."""
from destinazione import *
BITS=[1,2,4]
def make(q):
    b=q[:,1];I=eplans(q)['I150'];assert set(b)<={0.,.25,.5,.75}
    idx=np.where(b==.25,1,np.where(b==.5,2,np.where(b==.75,4,0)))
    plans={i:np.where((idx&i>0)[:,None],I,q) for i in range(8)}
    np.testing.assert_array_equal(plans[7],I)
    starts=np.r_[0,np.flatnonzero(np.diff(idx)!=0)+1,len(idx)]
    intervals=[(lo,hi) for lo,hi in zip(starts[:-1],starts[1:]) if idx[lo]>0]
    return plans,intervals
def run(e,g,chk,ab,replay):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,h,end=compiled(e,g)
    b=getclosurevars(audit).nonlocals;mo=e['mo']
    ref=load(T/f'{m}_{g}_G5E.npz');a={};plans,intervals=make(q)
    def simulate(sc,qq):
        y,o,c=fast(sc,qq)
        u=verifica.conto(e,sc,0,ids,w,qq,b['br'],b['cp'],b['dist'],y,o)
        return y,o,u
    for sc,(lag,frac,bp,slip) in S.items():
        for i,qq in plans.items():
            tag=str(i);y,o,u=simulate(sc,qq)
            if i in (0,7):
                name='Z' if i==0 else 'I150'
                verify(y,o,ref[sc+name],ref[sc+name+'o'])
            if full:
                def py(fee,rate):
                    return e['sim'](m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=rate,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']),fisso=fee)
                yy,oo,*_=py(1,bp);verify(y,o,yy,oo)
                if i in (0,7):
                    y0,o0,*_=py(0,0)
                    assert not o0['fee'].any()
                    v=inventory(e,y0,o0);assert v['cash'].min()>=-1.e-7 and v['lots'].min()>=0
                    a[sc+tag+'free']=y0;a[sc+tag+'freeo']=o0
            chk.append(dict(area=m,gruppo=g,regola=tag,scenario=sc,secondo=int(full),**{x:u[x] for x in ['saldi','ordini','errore_max','cassa_min','margine_min','max_titoli','oltre_due']}))
            a[sc+tag]=y;a[sc+tag+'o']=o
        if not full:continue
        z=a[sc+'0'];v=a[sc+'7'];orig=metric(z,mo);inc=metric(v,mo)
        def remove(i_list,label):
            r=plans[7].copy()
            for i in i_list:
                lo,hi=intervals[i];r[lo:hi]=q[lo:hi]
            y,o,u=simulate(sc,r);res=metric(y,mo)
            a[sc+'senza'+label]=y;a[sc+'senza'+label+'o']=o
            return dict(area=m,scenario=sc,intervalli=len(i_list),righe=len(o),**res,relativo=100*(y[-1]/z[-1]-1),var_ord22=res['ord22']-orig['ord22'],
                        perso=v[-1]-y[-1],perso22=inc['ord22']-res['ord22'],errore=u['errore_max'])
        vlist=[]
        for i,(lo,hi) in enumerate(intervals):
            d=remove([i],str(i));vlist.append(d)
            ab.append(dict(**d,numero=i+1,primo=str(e['days'][lo])[:10],ultimo=str(e['days'][hi-1])[:10],livello=q[lo,1]*100,durata=hi-lo))
        for field in ('perso','perso22'):
            selected=sorted([i for i,d in enumerate(vlist) if d[field]>1.e-7],key=lambda i:-vlist[i][field])[:3]
            d=remove(selected,field)
            replay.append(dict(**d,criterio=field,episodi=len(vlist),positivi=sum(z[field]>1.e-7 for z in vlist),minimo_singolo=min(z['relativo'] for z in vlist),minimo_singolo22=min(z['var_ord22'] for z in vlist)))
    np.savez(T/f'{m}_{g}_G5F.npz',**a);print(m,g,len(intervals),flush=True)
def main():
    chk=[];ab=[];replay=[]
    for m in AREAS:
        e=area(m)
        for g in G:run(e,g,chk,ab,replay)
    c=write5(chk,'auditF_completo',True)
    write5(ab,'episodi',True);write5(replay,'esclusioni')
    assert len(c)==93*8*4
    write5(c.groupby(['area','regola'],as_index=False).agg(conti=('scenario','size'),saldi=('saldi','sum'),righe=('ordini','sum'),errore=('errore_max','max'),cassa=('cassa_min','min'),margine=('margine_min','min'),repliche=('secondo','sum')),'auditF')
if __name__=='__main__':main()
