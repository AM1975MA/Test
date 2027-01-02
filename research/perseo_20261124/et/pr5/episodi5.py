"""Controlli retrospettivi di PR5E. Date già esaminate in PR3 e PR5A."""
import libero as lib
from libero import *
def prove():
    lib.init()
    full=load(U/'TR_FULL_N.npz');e=area('TR');mo=e['mo']
    fk,t,a,q,B=lib.PRE(e,'FULL',lib.F[1]);out=[];ar={}
    for s in ['n2','n1']:
        y,o,c,err=fk(s,t['RQ'],py=True)
        verify(y,o,full[s+'RQK'],full[s+'RQKo'])
        z=full[s+'G6Br']
        for i in np.flatnonzero(t['RQ']):
            skip=t['RQ'].copy();skip[i]=False
            yy,oo,*_=fk(s,skip,py=True)
            x=monthly(yy,mo)
            ar[s+str(i)]=yy;ar[s+str(i)+'o']=oo
            out.append(dict(sc=s,piano=e['days'][a['h'][i]],attuato=int(c[a['h'][i]:a['end'][i],2:].any()),saldo_senza=yy[-1],euro=y[-1]-yy[-1],quota_delta=100*(y[-1]-yy[-1])/(y[-1]-full[s+'G6B'][-1]),r22=perf(x[M22]),r47=perf(x[M47]),r13=perf(x[M13]),vs_G6B=perf(x-z)))
    save5(out,'omissioni')
    # Controfattuale di un solo strumento-giorno. Tutta la storia fino alla vendita resta identica.
    pick=pd.read_csv(U/'parziali.csv').query("area=='TR' and sc=='v2' and mod=='G6B' and data=='2020-04-16'").squeeze()
    ix=np.flatnonzero(e['days']==np.datetime64(pick.data)).item();j=int(pick.id)
    assert e['ok'][ix,j] and pick.da_vendere==102 and pick.vendute==57
    old=full['v2G6Bo'];e.pop('cmp',None)
    e['vol'][ix,j]=e['med'][ix,j]=1.e12
    fn=lib.PRE(e,'FULL',lib.F[0])[0]
    yy,oo,*_=fn('v2',t['Z'],py=True)
    verify(yy[:ix+1],oo[oo['day']<ix],full['v2G6B'][:ix+1],old[old['day']<ix])
    def fill(x):return x[(x['day']==ix)&(x['id']==j)&(x['qty']<0)]
    assert fill(oo)['qty'].sum()==-102 and fill(old)['qty'].sum()==-57
    assert fill(oo)['price'][0]==fill(old)['price'][0]
    ar.update(esempio=yy,esempio_o=oo)
    np.savez_compressed(U/'omissioni.npz',**ar)
    print('stesso ordine, due esiti simulati verificati')
if __name__=='__main__':prove()
