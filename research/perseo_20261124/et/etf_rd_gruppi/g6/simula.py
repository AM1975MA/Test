"""Conti autonomi. Verifica delle scritture, costi e test di esclusione."""
from stima import *
def readplan(e,g):
    m=e['m'];a=load(D6/f'{m}_{g}_rami.npz');p=load(D6/f'{m}_{g}_stime.npz')
    act={tag:p['act'+tag] for tag in TAGS6[2:]}
    obj=plans(e['pp'][g+'_Z_q'],e['pp'][g+'_Z_w'],a,act)
    return a,p,act,obj
def maincase(e,g):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,h,end=compiled(e,g)
    a,p,act,obj=readplan(e,g)
    ref=load(T/f'{m}_{g}_G5E.npz');b=getclosurevars(audit).nonlocals
    mat={};checks=[];mo=e['mo']
    for sc,(lag,frac,bp,slip) in S.items():
        def py(qq,fee,rate):
            return e['sim'](m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(q)-1,lag=lag,volume=frac,bp=rate,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']),fisso=fee)[:2]
        for tag in TAGS6:
            qq=obj[tag];y,o,_=fast(sc,qq)
            tok=sc+tag
            if tag in ('Z','I150'):verify(y,o,ref[tok],ref[tok+'o'])
            v=audit(sc,y,o,qq)
            checks.append([v[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')])
            mat[tok]=y;mat[tok+'o']=o
            if full:
                verify(y,o,*py(qq,1,bp))
                y0,o0=py(qq,0,0)
                assert not o0['fee'].any() and inventory(e,y0,o0)['cash'].min()>=-1.e-7
                mat[tok+'free']=y0;mat[tok+'freeo']=o0
        if not full:continue
        choice=act['D'];ind=np.flatnonzero(choice)
        base=monthly(mat[sc+'D'],mo)
        def minus(idx):
            q0=obj['D'].copy()
            for i in idx:
                sl=slice(a['h'][i],a['end'][i]);q0[sl]=obj['I150'][sl]
            y,o,_=fast(sc,q0);audit(sc,y,o,q0)
            return y,o
        tmp=[]
        # Tutti i contributi, compresi quelli che ricadono nei 22 per trascinamento.
        for i in ind:
            y,o=minus([i]);dx=base-monthly(y,mo)
            tmp.append([i,dx[MASK['ord22']].sum(),dx.sum(),dx[MASK['forti']].sum()])
        r=np.array(tmp).reshape(-1,4);j=np.argsort(-r[:,1],kind='stable')
        excl=r[j[r[j,1]>1.e-12][:3],0].astype(int)
        y,o=minus(excl)
        mat[sc+'ab']=r;mat[sc+'cut']=excl;mat[sc+'meno']=y;mat[sc+'menoo']=o
    np.savez(D6/f'{m}_{g}_conto.npz',check=np.array(checks),**mat)
if __name__=='__main__':
    t=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            if not (D6/f'{m}_{g}_conto.npz').exists():maincase(e,g)
            print(m,g,round(time.time()-t,1),flush=True)
