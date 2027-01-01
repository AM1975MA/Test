"""Esecuzione separata delle tre ipotesi post hoc KR38."""
import conto as C
from conto import *
from simula import analyse
EX=['Divergenza','Conferma','Breve']
def case(g):
    m=C.area;mo=C.mo;run=C.plan(g);base=read(D/f'{m}_{g}_base.npz')
    t=read(D/f'{m}_{g}_scelte.npz')['continuita']
    q=action[(action.area==m)&(action.gruppo==g)].reset_index(drop=True)
    ifset=q.stato=='Meno_forte'
    assert np.array_equal(ifset,((q.mercato<=0)&(q.continuita>0)))
    mat=np.ones((len(EX),len(t)))
    q['Divergenza']=q['Breve']=ifset;q['Conferma']=False
    for i in np.flatnonzero(ifset):
        a,b=q.h[i],q.stop[i]
        mat[0,a:b]=.75;mat[2,a:a+5]=.75
        assert t[a]>0
        pos=np.flatnonzero(t[a:b]<=0)
        if len(pos):
            j=a+pos[0];end=np.flatnonzero(t[j:b]>0)
            k=j+end[0] if len(end) else b
            mat[1,j:k]=.75;q.loc[i,'Conferma']=True
    if g=='FULL':q.to_csv(D/f'{m}_extra.csv',index=False)
    z=monthly(base['c1'],mo);rows=[];path={};ordini={}
    for sc in S:
        b=monthly(base[sc],mo)
        for r,v in zip(EX,mat):
            y,o=run(sc,v)
            err,mc,_=C.audit.audit(C.E,o,0,y,sc,10000.)
            assert np.array_equal(y[:mo[24]+1],base[sc][:mo[24]+1])
            ordini[sc+'_'+r]=o;path[sc+'_'+r]=y
            a=analyse(y,o,mo,b,z)
            rows.append(dict(area=m,gruppo=g,scenario=sc,regola=r,calcolo=r,errore=err,cassa=mc,sedute_ridotte=(v[mo[24]-1:mo[60]-1]<1).sum(),**a))
    np.savez_compressed(D/f'{m}_{g}_aggiunta.npz',**path)
    np.savez_compressed(D/f'{m}_{g}_extraord.npz',**ordini)
    np.savez_compressed(D/f'{m}_{g}_riduzioni.npz',mult=mat)
    return rows
def calculate():
    global action
    action=pd.read_csv(D/'azioni.csv')
    rows=[];start=time.time()
    for m in AREAS:
        C.environment(m);rows+=C.pool(case);print(m,len(rows),time.time()-start,flush=True)
    t=save(rows,'nuovi',True);assert len(t)==558*len(EX)
    save(t[t.gruppo=='FULL'],'nuovi')
    save(t.groupby('area',as_index=False).agg(casi=('regola','size'),massimo_errore=('errore','max'),minimo_contante=('cassa','min')),'audit2')
def extended():
    import robustezza as R
    R.RULE=R.RULE[:-1]+EX+['Comune']
    def write(data,name,priv=False):
        a=pd.DataFrame(data)
        if name=='famiglia':return save(a,'famiglia2')
        if name=='bande' and not priv:return save(a,'bande2')
        if not priv and 'regola' in a.columns:a=a[a.regola.isin(EX)]
        return save(a,name+'X',priv)
    R.save=write
    R.agg(True);R.resample(True)
if __name__=='__main__':
    if 'replay' not in sys.argv:calculate()
    extended()
