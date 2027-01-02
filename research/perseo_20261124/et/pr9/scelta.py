"""Origini U109, modifiche F7 condizionate e riempimento W19 sui 31 perimetri TR."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os,warnings,inspect
from types import SimpleNamespace as NS
from functools import lru_cache
R=Path(__file__).resolve().parents[1];T=R/'tmp9';P=R/'priv9';O=R/'pr9/out'
sys.path.insert(0,str(R/'pr8'));from temi import labels,eventi,ids,campo,ref,info
os.chdir(R/'tmp8x/tri');sys.path.insert(0,str(Path.cwd()))
import selezione as sl,griglia as gr,conto as ct,cluster
from griglia import *
import conto as ct
warnings.filterwarnings('ignore',category=RuntimeWarning)
G=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
def save(rows,k,priv=False):
    pd.DataFrame(rows).to_csv((P if priv else O)/(k+'.csv'),index=False,float_format='%.13g')
def getp():
    p=pd.read_csv(T/'privato/piani_ricalibrati.csv',float_precision='round_trip').query("market=='TR' and date<'2026-11-02'").reset_index(drop=True)
    s=pd.read_csv(P/'scelte.csv')
    assert (p.date.iloc[1:].values==s.date).all() and (p.known.iloc[1:].values==s.known).all()
    for c in 'ab':
        assert np.array_equal(p['origin_'+c].values[1:],s[c])
        p.loc[1:,'origin_'+c]=s[c].values
        p.loc[~p.changed,c]=p.loc[~p.changed,'origin_'+c]
    assert p.changed.sum()==4 and p.a.notna().sum()==105
    return p
def hist(p):
    # Usare esattamente il codice W19 di gestione di ammissibilità, conferma e riempimento.
    src=(T/'W19/piani.py').read_text()
    h=src[src.index('def hist(m):'):src.index('def ridge(')]
    h=h[:h.index(' raw=')]+""" raw=dict(np.load(R/'tmp8/data/Perseo_F29/frozen/corrette/TR.npz'))
 d=pd.DatetimeIndex(raw['dates']);ds=pd.DatetimeIndex(np.load(R/'sim8/TR_mercato.npz')['days'])
"""+h[h.index(' o=d.get_loc'):]
    h=h[:h.index(' feats=[]')]+""" feats=[]
 t=pd.read_csv(R/'tmp8/data/W17/privato/universo.csv',keep_default_na=False).query("market=='TR'").reset_index(drop=True)
 names=pd.Index(raw['names']);n=len(names);assert np.array_equal(t.ticker,names)
 fam=pd.factorize(t.family)[0]
 r=pd.read_csv(P/'ranghi.csv.gz');r=r[r.eligible & r['rank'].notna() & r.ticker.isin(names)]
 ords={dt:names.get_indexer(g.sort_values(['rank','ticker']).ticker) for dt,g in r.groupby(r.date.str[:7])}
 assert sum(map(len,ords.values()))==100471
 p=pairs
"""+h[h.index(' ix=ds.get_indexer'):]
    h=h.replace(',mom6=[momentum(h,feats[i][0]) for i,h in enumerate(hs)]','')
    fc=pd.concat([pd.read_csv(x,usecols=['market','date','ticker','position','ok']) for x in sorted((T/'et119/out').glob('forecast*.gz'))])
    assert fc.ok.sum()==84278
    env=dict(globals(),pairs=p,fc=fc,sel=cluster,H={})
    exec(h+'\n'+src[src.index('@lru_cache',src.index('def ridge(')):src.index('def scenario(')],env)
    b=env['hist']('TR');env['H']={'TR':b}
    return b,env['histplan']
def init(b,p,keep=None):
    a=dict(np.load(R/'priv8/intero.npz'));m=np.load(R/'sim8/TR_mercato.npz')
    code=inspect.getsource(gr.grid)
    code=code[:code.index(' cl=c.loc[d]')]+""" ar=tuple(data['x_'+k] for k in ['op','lo','pc','ok','conf','med','div'])
"""+code[code.index(' ix=np.r_'):]
    code=code.replace('motore.prepara(q,ar,v.loc[d].values)','motore.prepara(q,ar,data["x_vol"])')
    code=code.replace('barre.brake(q,params())','q["dist"]=np.load(R9/"orig/work/W31/privato/distanze/FULL_I.npz")["TR"]')
    env=dict(vars(gr),R9=R);exec(code,env);z=env['grid']('PR9',a)
    z.ix=b.ix;z.test=z.ix>=z.start;z.first=z.ix[z.test][0];z.av=np.ones(b.n,bool) if keep is None else keep
    z.cut=z.d.searchsorted(p[['prior','known']].apply(pd.to_datetime).min(axis=1),side='right')-1
    assert (z.cut[z.test]<z.ix[z.test]).all()
    for k in ['recovery','cooldown_rule','ud1','uneg','gap']:
        v=m[k]
        if k=='gap':v=np.pad(v,((0,0),(0,2)))
        z.q[k]=v
    # Alimentare il simulatore con le difese storiche verificate, mantenendo le serie nominali per ETF.
    z.sim=motore.prepara(z.q,z.ar,a['x_vol'])
    gr.S['n0']=(0,1.,15,10)
    return z
def build(z,p):
    code=inspect.getsource(sl.proposals)
    code=code[:code.index(' s11=')]+""" s11=np.load(T9/'tmp04/variante/FULL/s11.npz')['I']
 tab=s11[s11[:,11]==2];assert len(tab)==z.test.sum()
 flip=np.zeros(len(z.ix),'u1');flip[z.test]=(tab[:,12]>.5)&(tab[:,13]>0)
"""+code[code.index(' q=z.q;lib='):]
    code=code.replace('mode[:mo_first(z)]=0','mode[:mo_first(z)]=0')
    v=dict(vars(sl),T9=T);exec(code,v)
    return v['proposals'](z,p)
def chain(z):
    # F11/settimane.py e F12/ranking.py impiegano chiusure non riempite.
    src=inspect.getsource(ct.chain)
    assert src.count('pd.DataFrame(e.L).ffill().values')==1
    # F09 TR, misura() include le distribuzioni maturate fra le due aperture.
    assert src.count('return (e.ar[0][v,a])/')==1
    src=src.replace('return (e.ar[0][v,a])/','return (e.ar[0][v,a]+e.ar[6][u+1:v+1,a].sum())/')
    v=dict(vars(ct));exec(src.replace('pd.DataFrame(e.L).ffill().values','e.L'),v)
    return v['chain'](z)
def compare(z):
    x=np.load(R/'orig/run/TR_piani.npz');j=np.r_[x['ix'],z.N][x['FULL_ids']]
    r={'ids':j,**{k:x['FULL_'+k] for k in ['w','mode','cap','shock']}}
    for k,a in zip(r,[z.j,z.w,z.mode,z.cap,z.shock]):
        bad=np.flatnonzero((r[k]!=a).reshape(z.n,-1).any(1));print(k,len(bad),list(z.d[bad[:3]].astype(str)),r[k][bad[:2]],a[bad[:2]],flush=True)
    return r
def run():
    p=getp();b,fn=hist(p);u=labels();rows=[]
    for g in (G[:1] if 'rapido' in sys.argv else G):
        keep=np.ones(b.n,bool) if g=='FULL' else u[g].values
        v=fn(b,keep);r=np.load(T/f'tmp04/variante/{g}/TR_B.npz')
        for k in ['D','NO_CLUSTER']:
            tmp,mode=v[k];np.testing.assert_allclose(tmp,r[k],rtol=0,atol=1.e-12,equal_nan=True)
            np.testing.assert_array_equal(mode,r[k+'_mode'])
            rows.append(dict(gruppo=g,metodo=k,eventi=len(b.events),coincidono=len(b.events),cambio_coppia=(tmp[0,1:,5]==0).sum(),F7=tmp[0,1:,6].sum(),modalita=mode.shape[1]))
        if g=='FULL':s=v
    if 'rapido' not in sys.argv:save(rows,'scelte')
    print('W19 corretto')
    z=build(init(b,p),s)
    r=compare(z)
    for k,a in zip(r,[z.j,z.w,z.mode,z.cap,z.shock]):np.testing.assert_array_equal(r[k],a,err_msg=k)
    forms=chain(z)
    old=np.load(R/'sim13r/TR_piani.npz');ans=lines(z,forms,old)
    save(ans,'conto')
def lines(z,forms,old):
    for k,a in zip(['ids','w','q'],forms['Z']):
        v=old['FULL_Z_'+k];print(k,'errori',np.sum((v!=a).any(1)),flush=True);np.testing.assert_array_equal(v,a)
    ref=np.load(R/'priv6/calcolo.npz');ans=[]
    for d in [2,1,0]:
        y,o=ct.verify(z,forms['G6B'],'n'+str(d))
        a='FULLn'+str(d)+'G6B'
        np.testing.assert_allclose(y,ref[a],atol=2e-8,rtol=0)
        np.testing.assert_array_equal(o,ref[a+'o'])
        ans.append(dict(ritardo=d,sedute=len(y),ordini=len(o),saldo=y[-1],massimo=abs(y-ref[a]).max()))
    return ans
if __name__=='__main__':run()
