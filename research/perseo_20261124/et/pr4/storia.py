"""PR4A · Recupero degli antecedenti su TR v2. Dove disponibili anche c1 e c2."""
import sys
sys.path.insert(0,'pr3')
from prova import *
from core import adjust
from prove import test as pr2test
from apprendi import market
from liquidita import assign
U=Path('priv4');OUT4=Path('pr4/out')
def save4(a,k,priv=False):pd.DataFrame(a).to_csv((U if priv else OUT4)/(k+'.csv'),index=False,float_format='%.12g')
def basic(y,mo):
    x=monthly(y,mo)
    return dict(**risk(y,mo),r22=perf(x[M22]),r47=perf(x[M47]),r13=perf(x[M13]),r69=perf(x[~M13]),pos22=(x[M22]>0).sum())
def history():
    e=area('TR');market(e);g='FULL';mo=e['mo']
    run,ids,w,z=sim(e,g);pl=pr2test(e,ids,w,z)[0]
    W=load(file(e,g,'liq'));new,ev=assign(e,g,ids,w,z,load(file(e,g)));np.testing.assert_array_equal(new,W['alternative'])
    fast,check,*_,h,end=compiled(e,g)
    ga=load(file(e,g,'conto'))
    old=load(D/'TR_full.npz')
    tab=pd.read_csv('g3/fattoriale.csv').query("area=='TR' and lag==2 and volume==0.01 and pb==15 and stop==10").set_index('periodo')
    rows=[];mat={}
    for s in ['v2','c1','c2','v1','s2','s1']:
        prev={}
        def add(k,y,o=None,src='ricalcolo'):
            assert len(y)==len(e['days']) and y[0]==10000
            hh=hashlib.sha256(y.round(7).tobytes()).hexdigest()
            rows.append(dict(sc=s,mod=k,fonte=src,**basic(y,mo),uguale=prev.get(hh,'')))
            prev.setdefault(hh,k);mat[s+k]=y
            if o is not None:mat[s+k+'o']=o
        for k,r in pl.items():
            y,o=run(s,r,audit=True,python=True)
            if k=='G6B':verify(y,o,old[s+k],old[s+k+'o'])
            add(k,y,o)
        y,o=run(s,z,new,audit=True,python=True)
        if s[0]!='v':verify(y,o,W[s+'W'],W[s+'Wo'])
        if s=='v2':
            b=basic(y,mo);np.testing.assert_allclose([b['saldo']/100-100,b['r22'],b['r13'],b['r69']],tab.loc[['intero','ord22','forti','altri69'],'W'],rtol=0,atol=2e-6)
        add('G3-W',y,o)
        for k in 'JKXY':
            i,x,r=[e['pp']['FULL_'+k+'_'+v] for v in ['ids','w','q']]
            y,o=run(s,r,i,x,True,True)
            if s[0]!='v':
                tok=key(g,s,k);verify(y,o,e['ref'][tok],e['orders'][tok])
            add('F13-'+k,y,o)
        for k in 'AVTBMNPC':
            r=adjust(z,h,end,ga['gate_'+k]) if k!='C' else z
            y,o,c=fast(s,r,band=.05 if k=='C' else .01);check(s,y,o,r)
            if s[0]!='v':verify(y,o,ga[s+k],ga[s+k+'o'])
            add('G3-'+k,y,o)
        for p,keys in [('g8priv/TR_conto.npz',['A','P','M','L','ML','G8']),('g8priv/TR_robusto.npz',['R','U']),('g8priv/TR_orizzonti.npz',['RQ','Q']),('g9priv/TR_conto.npz',['D','N','S','P','M','G9','F'])]:
            ar=load(p)
            for k in keys:
                if s+k in ar:add(p[:2].upper()+'-'+k,ar[s+k],ar[s+k+'o'],'archivio')
        for k in ['RQ','F','G9','K','RQK','FK']:
            add('PR3-'+k,old[s+k],old[s+k+'o'],'PR3')
    save4(rows,'storico')
    np.savez_compressed(U/'storico.npz',**mat)
    print(len(rows))
if __name__=='__main__':history()
