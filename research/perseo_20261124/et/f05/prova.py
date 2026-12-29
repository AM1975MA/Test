"""F05. Da una copia privata della radice conti F03, con argomenti tmp04, output e mercato."""
import os,sys,inspect,hashlib,time,csv
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()))
import attribuzione as a
from motore import prepara
T,U=map(lambda t:Path(t).resolve(),sys.argv[1:3])
U.mkdir(exist_ok=True,parents=True)
m=sys.argv[3]
assert m in a.A and __debug__
start=time.time()
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,records):
    pd.DataFrame(records).to_csv(U/f'{m}_{tag}.csv',index=False,float_format='%.14g')
def innesto():
    original=a.data
    def select(path,keys):
        parts=str(path).split('/')
        if parts[0]=='W19':path=T/'variante'/parts[-2]/parts[-1]
        if parts[0]=='W23':path=T/'variante'/parts[-1].split('_')[0]/'s11.npz'
        return original(path,keys)
    a.data=select
    s=inspect.getsource(a.signals)
    for x,y in [('np.testing.assert_array_equal(r[:first],expected[:first])','pass'),("if name=='BP' or k in ['cap','br','shock']:","if k in ['cap','br','shock']:"),("raw=B['assembly']","result_lib=lib;raw=B['assembly']"),("return result,ref", "result.update({str(i):tuple(x[i] for x in result_lib) for i in range(13)})\n    return result,ref")]:
        assert s.count(x)==1
        s=s.replace(x,y)
    exec(s,vars(a))
def combine(lib,index,mo):
    n=len(lib[0][0])
    ix=np.array(index)[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
    return tuple(np.stack(z)[ix,np.arange(n)] for z in zip(*lib))
def w11(mo):
    with np.load(T/f'r/W10/{m}_obiettivi.npz') as z:
        names=[k[:-4] for k in z.files if k.endswith('_ids')]
        lib=[tuple(z[k+'_'+field] for field in ('ids','weights','mode','brake','cap','shock')) for k in names]
    assert len(names)==13 and names[11]=='H_E0414'
    sel=pd.read_csv(T/'r/W11/scelte.csv')
    for s,k in [('LIB','libero'),('GRA','graduale')]:
        u=sel[(sel.area==m)&(sel.modello=='Esteso_'+k)]
        assert len(u)==34 and (u.fino<u.mese).all()
        yield s,combine(lib,[names.index(n) for n in u.scelta],mo)
innesto()
groups=a.G
plans=a.allplans(m,groups)
base,mo=plans['FULL'][:2]
orig=dict(w11(mo))
base.update(orig)
with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:
    bm=list(z['tickers']).index(z['bm'].item())
    t=base['BP']
    one=np.zeros_like(t[1]);one[:,0]=1.
    base['ETF']=(np.full_like(t[0],bm),one,t[2],np.ones(len(one),bool),np.ones(len(one)),np.zeros(len(one),bool))
days,ix,lookup,q,arrays,vol=a.market(m,plans)
n=len(days)
assert np.all(mo==np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:old_dist=z['dist'][:,ix]
sim=prepara(q,arrays,vol)
info('preparati',len(ix))
scenarios={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50),'c0':(0,.1,15,10)}
meta='parziali manca_vendita stop_differiti blocchi_cassa coda_sedute coda_finale max_linee mancati_prezzo mancati_mediana parziali_o_ridotti riesami ignorati ridotti_cassa allarmi stop_dopo_movimento err_prenotazione'.split()
navs={};orders={};rows=[];choices=[];mont=[];proofs=[];inner={}
def execute(plan,dist,begin,sc,method,end=82,passive=False):
    ids,w,mode,br,cp,shock=plan
    assert np.all(lookup[ids[w>0]]<len(ix))
    lag,part,bp,slip=scenarios[sc]
    b=dist if br.all() else np.where(br[:,None],dist,.055)
    return sim(m,lookup[ids],w,mode,b,cp,mo[begin],mo[end],lag,bp,slip,1,part,shock,metodo=method,passivo=passive)
def record(period,g,sc,name,method,plan,dist):
    key='_'.join([period,g,sc,name,method])
    assert key not in navs
    begin=0 if period=='lungo' else 48
    v,f,lim=execute(plan,dist,begin,sc,method,passive=name=='ETF')
    assert (v>0).all() and (f['day']>=mo[begin]).all() and (f['day']<mo[-1]).all()
    ff=f.copy();ff['id']=ix[ff['id']]
    if name=='ETF':assert len(ff)==1
    navs[key]=v;orders[key]=ff
    t=days[mo[begin]:]
    row=dict(chiave=key,area=m,gruppo=g,periodo=period,scenario=sc,ramo=name,metodo=method,**a.metric(v,t),ordini=len(f),costi=f['fee'].sum(),stop=int(f['stop'].sum()),**dict(zip(meta,lim,strict=True)))
    assert row['err_prenotazione']<1e-6
    for b,e,tag in [(48,82,'dal2024'),(begin,72,'fino2025'),(72,82,'nel2026')]:
        u=v[mo[b]-mo[begin]:mo[e]-mo[begin]+1]
        row[tag]=a.metric(u,days[mo[b]:mo[e]+1])['CAGR'] if tag!='nel2026' else 100*(u[-1]/u[0]-1)
    rows.append(row)
    if g=='FULL' and sc=='c1':info(key,round(row['CAGR'],2),round(row['MaxDD'],2))
    if period=='lungo' and method=='B' and sc!='c0':
        tag=g+'_'+('cap_rit' if sc[0]=='c' else 'vol1')+'_prenotata_'+name
        for kind,sample in [('nav',v),('ordini',ff)]:
            with np.load(T/('rev'+sc[1])/f'esiti/{m}_{kind}.npz') as ar:
                np.testing.assert_array_equal(sample,ar[tag],err_msg=key)
    return v
def pick(g,book,method,dyn):
    lib=[book[str(k)] for k in range(13)]
    V=[];D=[]
    for j,u in enumerate(lib):
        v,f,_=execute(u,dyn,27,'c1',method,end=81)
        inner[g+'_'+method+'_'+str(j)]=v
        # I conti interni sono indipendenti dalla selezione. NAV ante ordini.
        cut=mo[47:81]-mo[27];assert len(cut)==34
        V.append(v[cut]);D.append(np.maximum.accumulate(1-v/np.maximum.accumulate(v))[cut])
        # Controprova per troncamento dell'interno con ordine terminale escluso
        if g=='FULL' or j==(a.G.index(g)%13):
            end=47+(a.G.index(g)*7+j*3)%34
            q0,f0,_=execute(u,dyn,27,'c1',method,end=end)
            np.testing.assert_array_equal(q0,v[:len(q0)])
            np.testing.assert_array_equal(f0,f[f['day']<mo[end]])
            proofs.append(dict(area=m,gruppo=g,metodo=method,colonna=j,taglio=str(days[mo[end]])[:10],esiti=len(q0),ordini=len(f0),differenze=0))
    V,D=map(np.array,(V,D))
    maps={}
    for name,l in [('L',0.),('A',1.)]:
        score=np.log(V/10000.)-l*np.maximum(0,np.log1p(-D[0])-np.log1p(-D))
        win=(score>=score.max(0)-1e-12).argmax(0)
        maps[name]=combine(lib,win,mo)
        for t,k in enumerate(win):
            assert mo[47+t]<mo[48+t]-5
            choices.append(dict(area=m,gruppo=g,metodo=method,ramo=name,mese=str(days[mo[48+t]])[:10],fino=str(days[mo[47+t]])[:10],scelta=k,saldo=V[k,t],calo=D[k,t],calo_R=D[0,t],punteggio=score[k,t]))
    return maps
for g,(book,_,first,keep) in plans.items():
    with np.load(f'W31/privato/distanze/{g}_I.npz') as z:dyn=z[m][:,ix]
    for k in list(map(str,range(13)))+['H','BP']:
        ids,w=book[k][:2]
        assert keep[ids[w>0]].all() and (w.sum(1)<=1.0000000001).all()
    if g=='FULL':
        for sc in scenarios:
            for name in ['LIB','GRA']:
                for method in ['V','B','C']:
                    record('ponte',g,sc,name,method,book[name],old_dist)
            record('breve',g,sc,'ETF','B',book['ETF'],np.ones_like(dyn))
    for name in ['H','BP']:
        for sc in scenarios:
            if sc=='c0' and g!='FULL':continue
            for method in (['B','C'] if sc=='c0' else ['B','P','R','M','C']+(['G','S'] if g=='FULL' else [])):
                record('lungo',g,sc,name,method,book[name],dyn)
    for method in ['B','C']:
        maps=pick(g,book,method,dyn)
        maps.update(H=book['H'],BP=book['BP'],E=book['11'])
        for name,plan in maps.items():
            for sc in scenarios:
                if sc=='c0' and g!='FULL':continue
                record('breve',g,sc,name,method,plan,dyn)
    info('OK',g,len(rows))
    if g=='FULL':write('anteprima',rows)
write('esiti',rows);write('scelte',choices);write('tagli',proofs)
for key,ar in [('nav',dict(days=days,**navs)),('interni',inner),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{key}.npz',**ar)
info('registrati',len(rows))
