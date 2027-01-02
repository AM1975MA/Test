"""TR. Come F26, osservatori c1/c2 congelati e conto O con gli attriti dello scenario."""
import sys
sys.path.insert(0,'f26')
from liste import *
from decisione import coppie,costruisci
from functools import lru_cache
import importlib.util
spec=importlib.util.spec_from_file_location('verifica4','pr2/verifica.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
assert m=='TR'
db=dict(e,ix=np.arange(nc));g='FULL'
args,cfg=contesto(g);_,base,w,mode,dist,cp=args
extra=prepara_gruppo(g,e,groups);ev={}
ref=np.load(V/'FULL_conti.npz');old=np.load('sim23/TR_nav.npz')
fixed=eta(ref['c1_O']);scelte=dict(zip(ref['h'],ref['scelte']))
rows=pd.read_csv(V/'FULL_scelte.csv');mat={};out=[]
cache={}
with np.load(V/'FULL_liste.npz') as li:
    for i in '12':
        u=[{k:v for k,v in row.items() if not pd.isna(v)} for row in rows[rows.osservatore=='c'+i].to_dict('records')]
        ev[i]=coppie(base,w,li['c'+i],u,n-1-int(i))
        cache[i]=carica(g,'c'+i,old)
S.update(v2=(2,.01,15,10),v1=(1,.01,15,10))
strong=pd.read_csv('private/f13/rientri/mesi_forti.csv').query("area=='TR' and regola=='H'")
mesi=days[mo[:-1]].astype('datetime64[M]').astype(str)
a=np.isin(mesi,strong.mese);b=(mesi>='2022-01')&(mesi<='2023-11')&(mesi!='2022-07');c=~(a|b)
assert (a.sum(),b.sum(),c.sum())==(13,22,47)
for sc in ['c2','s2','c1','s1','v2','v1']:
    lag,frac,bp,slip=S[sc];model,target,age=cache[sc[-1]]
    @lru_cache(maxsize=5000)
    def azione(z):
        t=month[int(z[0])];x,st=stato(e,z,age,bp)
        v=valuta(np.r_[x,extra(z)[:-1]],t,5,model,target,model['x'])
        q=scegli(st,v,model['se'][t],True)
        return (*z,q,*st[:6],*v,model['count'][t,2],*st[6:])
    for tag in 'OLABCDEF':
        if tag=='O':ids=base
        else:
            trigger=None if tag=='L' else (fixed if tag=='F' else eta(mat[sc+'O']))
            ids,_=costruisci(base,w,ev[sc[-1] if tag=='A' else '1'],tag if tag in 'CDE' else 'B',trigger,scelte,stop=n-1-lag)
        reg=[];wait=[]
        def decidi(z):
            v=azione(z);reg.append(v);return v[9]
        y,o,L,ctl=mot(m,ids,w,mode,dist,cp,0,n-1,**cfg,**scenario(sc),decidi=decidi,attese=wait)
        assert not ctl['anticipati'] and not ctl['nuovi_gap'] and L[-1]<1e-6
        logs=np.array(reg,float).reshape(-1,24),np.array(wait,int).reshape(-1,9)
        v=audit.conto(db,sc,0,ids,w,cfg['quote'],d[g+'_br'],cp,dist,y,o,logs)
        if sc[0]!='v':
            np.testing.assert_array_equal(y,ref[sc+'_'+tag])
            np.testing.assert_array_equal(o,ref[sc+'_'+tag+'_ord'])
        mat[sc+tag]=y;mat[sc+tag+'o']=o;mat[sc+tag+'i']=ids
        x=np.diff(np.log(y[mo]));perf=lambda mask:100*np.expm1(x[mask].sum())
        out.append(dict(sc=sc,mod='F26-'+tag,saldo=y[-1],calo=100*np.min(y/np.maximum.accumulate(y)-1),r22=perf(b),r47=perf(c),r13=perf(a),r69=perf(~a),pos22=(x[b]>0).sum(),ordini=len(o),err=v['errore_max']))
    print(sc,len(out),flush=True)
np.savez_compressed('priv4/f26.npz',**mat)
pd.DataFrame(out).to_csv('pr4/out/f26.csv',index=False,float_format='%.12g')
