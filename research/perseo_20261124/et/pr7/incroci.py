"""Conti incrociati di PR7, con esecuzione PR6 e verificatore F23."""
import sys
sys.path.insert(0,'pr6')
from confronta import *
from nome import leggi
from quando import save,PV
S['l0']=(0,1.,0,0)
def sostituisci(j,w,av,jh,wh,rev=False):
    a=j.copy();b=w.copy()
    for t in range(len(j)):
        usati=set(j[t,av[t]&(w[t]>0)])
        candidati=[x for x,v in zip(jh[t],wh[t]) if v>0 and x not in usati]
        if rev:candidati.reverse()
        for i in [0,1]:
            if w[t,i]>0 and not av[t,i]:
                if candidati:a[t,i]=candidati.pop(0)
                else:b[t,i]=0.
    assert not (((a[:,0]==a[:,1])&(b.min(1)>0))).any()
    return a,b
def execute(fn,sig,q,ii,ww,sc,py=False):
    d=getclosurevars(fn).nonlocals
    inp=getclosurevars(d['fast']).nonlocals['inp']
    old=d['w'].copy();p=inp[14]
    try:
        d['w'][:]=ww
        inp[14]=np.ascontiguousarray(ww,float)
        return fn(sc,sig,q,py,ii)
    finally:
        d['w'][:]=old;inp[14]=p
def main():
    lib.init();e=area('TR');mo=e['mo'];bm=int(e['bm'])
    u,A,j,w,q,av,same,bw=leggi()
    assert e['meta'].index.equals(u.index)
    old=np.load('priv6/calcolo.npz')
    top=pd.read_csv(PV/'contributi.csv').query("modello=='G6B' and ritardo==2").iloc[:3].id.to_numpy()
    np.testing.assert_array_equal(top,[1125,368,491])
    out={};rows=[];ex=[];sint=[]
    bf,t0,_,_,Q0=lib.PRE(e,'FULL',lib.F[0])
    for h,g in enumerate(G):
        fn,t,_,_,Q=lib.PRE(e,g,lib.F[0]);fk=lib.PRE(e,g,lib.F[1])[0]
        np.testing.assert_array_equal(Q,plans(q[h])['G6B'])
        jh,wh=j[h],w[h]
        zero=t['Z'];assert not zero.any()
        def conto(label,f,sg,z,ii,ww,free=False,limit=True,check=False):
            for d in [2,1,0]:
                sc=('l' if free else 'n')+str(d)
                py=(check or (h in [0,1,2,29,30] and not free))
                y,o,c,err=execute(f,sg,z,ii,ww,sc,py)
                if h and limit:assert (A[h-1,o['id']]|(o['id']==bm)).all()
                if label in ['G6B','RQK']:
                    name=g+sc+label;verify(y,o,old[name],old[name+'o'])
                base=old[g+'n'+str(d)+'G6B'];us=g+'_'+str(d)+'_'+label
                out[us]=y;out[us+'_o']=o
                rows.append(dict(gruppo=g,ritardo=d,prova=label,**metrics(y,mo),**trace(e,y,o),errore=err,python=int(py),vantaggio=y[-1]-base[-1]))
        conto('G6B',fn,zero,Q,jh,wh)
        conto('RQK',fk,t['RQ'],Q,jh,wh)
        conto('K',fk,zero,Q,jh,wh)
        conto('RQ',fn,t['RQ'],Q,jh,wh)
        conto('spostato',fk,np.r_[False,t['RQ'][:-1]],Q,jh,wh)
        conto('gratuito',fn,zero,Q,jh,wh,True)
        conto('meno3',fn,zero,Q,jh,wh*(~np.isin(jh,top)))
        if h:
            keep=av[h-1]
            for label,rev in [('mancanti',False),('inverso',True)]:
                jj,ww=sostituisci(j[0],w[0],keep,jh,wh,rev)
                assert A[h-1,jj[ww>0]].all()
                conto(label,bf,t0['Z'],Q0,jj,ww)
            conto('cassa',bf,t0['Z'],Q0,j[0],w[0]*keep)
            conto('scelte_meta',bf,t0['Z'],Q0,jh,wh)
            conto('gestione_meta',fn,zero,Q,j[0],w[0],limit=False)
        else:
            for i,ix in enumerate(top):conto('meno'+str(i+1)+'solo',fn,zero,Q,jh,wh*(jh!=ix))
        print(g,flush=True)
    data=pd.DataFrame(rows);save(rows,'conti',True)
    np.savez_compressed(PV/'incroci.npz',**out)
    for (d,lab),v in data.groupby(['ritardo','prova'],sort=False):
        for zona,part in [('TR',v[v.gruppo=='FULL']),('media30',v[v.gruppo!='FULL'])]:
            if not len(part):continue
            assert len(part)==(1 if zona=='TR' else 30)
            sint.append(dict(ritardo=d,prova=lab,paniere=zona,**part[['saldo','r22','r47','r13','calo','vol','ordini','spese','cassa','vantaggio']].mean().to_dict(),vince=(part.vantaggio>1e-7).sum(),n=len(part),python=part.python.sum(),errore=part.errore.max()))
    save(sint,'incroci')
    r=pd.DataFrame(sint).set_index(['ritardo','paniere','prova'])
    for d in [2,1,0]:
        def m(x):return r.loc[(d,'media30',x),'saldo']
        def f(x):return r.loc[(d,'TR',x),'saldo']
        full=f('G6B');final=m('G6B');diff=full-final
        a=full-m('mancanti');b=m('mancanti')-m('scelte_meta');c=m('scelte_meta')-final
        assert abs(diff-a-b-c)<1e-6
        tit=((full-m('scelte_meta'))+(m('gestione_meta')-final))/2
        ex.append(dict(ritardo=d,totale=diff,nomi_assenti=a,nuova_selezione_e_pesi=b,gestione=c,quota_assenti=100*a/diff,quota_ricomposizione=100*b/diff,quota_gestione=100*c/diff,prima_gestione=full-m('gestione_meta'),coppia_media_ordini=tit,gestione_media_ordini=diff-tit,assenti_inverso=full-m('inverso'),divario_senza3=f('meno3')-m('meno3'),divario_gratuito=f('gratuito')-m('gratuito'),aggiunta_RQK=(f('RQK')-m('RQK'))-diff))
    save(ex,'passaggi')
if __name__=='__main__':main()
