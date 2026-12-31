"""G6E. Stessi segnali e conti con capitale e data iniziali distinti."""
from origine import *
import subprocess
def factory_start():
    s=Path('g3/rapido.cpp').read_text()
    s=change(s,'double cash=10000,acc=0','int inizio=int(countlog[1]);double cash=countlog[0],acc=0')
    s=change(s,'for(int k=0;k<n;k++){','for(int k=inizio;k<n;k++){')
    s=change(s,'k==n-1||h<0','k==n-1||h<inizio')
    (D6/'riparti.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g6priv/riparti.cpp -o g6priv/riparti.so'.split(),check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'","D6/'riparti.so'")
    s=change(s,'def fast(sc,quote=q,band=.01):','def fast(sc,quote,start,capital,band=.01):')
    s=change(s,'cnt=np.zeros(n)','cnt=np.zeros(n);cnt[:2]=[capital,start]')
    s=change(s,'return y,out,cnt','return y[start:],out,cnt')
    d=globals().copy();exec(s,d);return d['compiled']
def multi(e,g,engine,rows):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,*_=engine(e,g)
    ctx0=getclosurevars(audit).nonlocals
    x,y0=origin(e,g,q);obj,_,_=split(x,y0,q)
    ref=load(D6/f'{m}_{g}_O.npz');mo=e['mo']
    acc=verifica.__dict__.copy();exec(inspect.getsource(verifica.conto),acc)
    if full:
        src=change(Path('gpriv/rep/f13/motore.py').read_text(),'cash=10000.','cash=initial')
        py={};exec(src,py)
        ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
        other=py['prepara'](e,ar,e['vol'])
    data={}
    for sc,(lag,frac,bp,slip) in S.items():
        for year in (range(2020,2027) if full else [2022]):
            a=(year-2020)*12;start=mo[a]
            for label in (['nuovo','storico'] if full and year in [2022,2024] else ['nuovo']):
                for tag in ('Z','I150','B','O1'):
                    qq=obj[tag];k=sc+tag
                    initial=ref[k][start] if label=='storico' else 10000.
                    y,o,_=fast(sc,qq,start,initial)
                    if year==2020:verify(y,o,ref[k],ref[k+'o'])
                    acc['INIZIALE']=initial
                    audit_result=acc['conto'](e,sc,start,ids,w,qq,ctx0['br'],ctx0['cp'],ctx0['dist'],y,o)
                    if full:
                        py['initial']=initial
                        v,r,*_=other(m,ids,w,e['prev'][g+'_mode'],ctx0['dist'],ctx0['cp'],start,len(q)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']))
                        verify(y,o,v,r)
                    tok=k+str(year)+label;data[tok]=y;data[tok+'o']=o
                    s=monthly(y,mo[a:]-start);dd,age=times(y)
                    def metric0(p):return perf(s[MASK[p][a:]])
                    base=ref[k];carry=monthly(base,mo)[a:]
                    rows.append(dict(area=m,gruppo=g,scenario=sc,partenza=year,scala=label,regola=tag,mesi=len(s),capitale=initial,
                        finale=y[-1],totale=perf(s),continuo=perf(carry),primi12=perf(s[:12]) if len(s)>=12 else np.nan,
                        calo=100*dd.min(),stallo=(age[mo[24]-start+1:mo[60]-start+1]>=63).sum() if a<=24 else np.nan,
                        ord22=metric0('ord22') if a<=24 else np.nan,triennio=metric0('triennio') if a<=24 else np.nan,
                        forti=metric0('forti'),nforti=MASK['forti'][a:].sum(),altri=metric0('altri69'),ordini=len(o),spese=o['fee'].sum(),
                        errore=audit_result['errore_max'],saldi=len(y)))
    np.savez(D6/f'{m}_{g}_start.npz',**data)
def main():
    start=time.time();engine=factory_start();rows=[]
    for m in AREAS:
        e=area(m);e['decisions']=pd.read_csv('g6priv/sim13r/'+m+'_decisioni.csv')
        for g in G:
            multi(e,g,engine,rows)
            print(m,g,round(time.time()-start,1),flush=True)
    d=put(rows,'ripartenze_tutte',True)
    sel=d.gruppo=='FULL';put(d[sel],'ripartenze')
    stats=[]
    for (m,sc),a in d[(d.scala=='nuovo')&(d.partenza>2020)].groupby(['area','scenario']):
        for ref in ('Z','I150'):
            for tag in ('I150','B','O1'):
                if tag==ref:continue
                for gruppo in ['intero','meta']:
                    b=a[(a.gruppo=='FULL')==(gruppo=='intero')].pivot(index=['gruppo','partenza'],columns='regola',values=['finale','ord22','triennio','primi12'])
                    r=100*(b.finale[tag]/b.finale[ref]-1)
                    assert len(r)==(6 if gruppo=='intero' else 30)
                    stats.append(dict(area=m,scenario=sc,gruppo=gruppo,rif=ref,regola=tag,n=len(r),favorevoli=(r>1.e-8).sum(),pari=(abs(r)<1.e-8).sum(),
                         mediana=r.median(),minimo=r.min(),massimo=r.max(),n12=b.primi12[tag].count(),primi12=(b.primi12[tag]>b.primi12[ref]+1.e-8).sum(),
                         n22=b.ord22[tag].count(),ord22=(b.ord22[tag]>b.ord22[ref]+1.e-8).sum(),triennio=(b.triennio[tag]>b.triennio[ref]+1.e-8).sum()))
    put(stats,'partenze')
if __name__=='__main__':main()
