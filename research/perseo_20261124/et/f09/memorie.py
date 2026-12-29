"""Primo livello annidato, su previsioni temporali fuori campione F08."""
import sys,time
from pathlib import Path
import numpy as np,pandas as pd
from criteri import G,eta,utilita,tempo,mature
from indicatori import allarga,feature,on_reference,performance
assert __debug__
P,F,U=map(Path,sys.argv[1:4])
U.mkdir(exist_ok=True,parents=True)
def chain(z,times,paths,n):
    t=z['t'][:n];start=int(t[0])+1
    mo=times[:t[-1]+1]
    sub={k:v[:mo[-1]+1] for k,v in paths.items()}
    y={k:utilita(v,sub['H'],mo) for k,v in sub.items()}
    diff=.5*(y['D']-y['R']+y['HD']-y['HR'])
    wt=0.; records=[];vv=[];valid=[];signs=[]
    for r,j in enumerate(t):
        h=z['h'][r];assert h==mo[j]+1
        a=mature(j,mo,h,start)
        w=np.zeros(82)
        if len(a):w[a]=tempo(a)
        rel=0.
        if len(a)>=6:
            u=diff[a]
            rel=w[a]@u/np.sqrt(w[a]@(u*u)+.0001)
            assert abs(rel)<=1
        target=np.clip(.5*rel,0,.5)
        wt=np.clip(target,max(0.,wt-.10),min(.5,wt+.10))
        theta=z['coef'][r,0];fast=z['coef'][r,1]
        alpha=np.array([wt,.25,target])
        b=theta+alpha[:,None]*(fast-theta)
        cross=b*theta<0
        b[:2]=np.where(cross[:2],0,b[:2])
        assert (b[:2]*theta>=0).all()
        records.append((wt,target,rel,len(a),mo[a[-1]+1] if len(a) else -1))
        vv.append(b);valid.append(w);signs.append(cross)
    fields=dict(zip(['peso','obiettivo','affidabile','n','ultimo'],np.array(records).T))
    return dict(**fields,coef=np.stack(vv),invertiti=np.stack(signs),pesi=np.stack(valid))
def run(m):
    t0=time.time()
    with np.load(F/f'{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo']
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        i=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert np.all(np.diff(i)==1)
        log=np.log(raw['close'][:i[-1]+1])
    banco={h:allarga(x,feature(x)) for h in mo[:-1]+1 for x in [log[i[h]-127:i[h]]]}
    rows=[];pred=[]
    with np.load(F/f'{m}_nav.npz') as v:
        np.testing.assert_array_equal(v['days'],days)
        for g in G:
            with np.load(F/f'{m}_{g}_fit.npz') as old:z=dict(old)
            paths={k:v[f'lungo_{g}_c1_{k}'] for k in ('H','R','D','HR','HD')}
            q=chain(z,mo,paths,len(z['t']))
            for end in (36,48,72):
                nr=int((z['t']<end).sum())
                check=chain(z,mo,paths,nr)
                for k,x in check.items():np.testing.assert_array_equal(q[k][:nr],x)
            scr=[];leaders=[]
            for r,(t,h) in enumerate(zip(z['t'],z['h'])):
                l,u=z['ends'][r:r+2];ids=z['ids'][l:u]
                dense,ext,raw,quality=banco[h]
                x=on_reference(raw[ids],dense[ids])
                old=(x@z['coef'][r,:2].T)*quality[ids,None]
                assert np.max(abs(old-z['score'][l:u,:2]))<1e-11
                s=(x@q['coef'][r].T)*quality[ids,None]
                ix=ids[np.argsort(-s,axis=0,kind='stable')[:2].T]
                scr.append(s);leaders.append(ix)
                assert q['ultimo'][r]<0 or h-q['ultimo'][r]>=5
                assert z['audit'][r,4]>=5
                rows.append(dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10],valide=int(q['n'][r]),
                     margine=h-int(q['ultimo'][r]) if q['n'][r] else np.nan,attesa_stima=z['audit'][r,4],affidabilita=q['affidabile'][r],
                     obiettivo=q['obiettivo'][r],peso=q['peso'][r],blocchi=q['invertiti'][r,0].sum(),
                     blocchi_M=q['invertiti'][r,1].sum(),inversioni_U=q['invertiti'][r,2].sum(),
                     inversioni_D=(z['coef'][r,0]*z['coef'][r,1]<0).sum(),proiezioni=len(ids)))
            q.update(**{k:z[k] for k in ['ids','ends','h','t']},score=np.concatenate(scr),coppie=np.array(leaders))
            np.savez_compressed(U/f'{m}_{g}_fit.npz',**q)
            # Solo dopo aver bloccato l'intera storia di previsione, misurare gli esiti lordi.
            for r,(t,h) in enumerate(zip(q['t'],q['h'])):
                l,u=q['ends'][r:r+2];ids=q['ids'][l:u]
                s=np.c_[z['score'][l:u,[0,1,4]],q['score'][l:u]]
                ix=np.vstack([z['coppie'][r,[0,1,4]],q['coppie'][r]])
                out=np.full((6,5),np.nan)
                if h+21<mo[-1]:
                    y=log[i[h+21],ids]-log[i[h],ids]
                    out=performance(y,s)
                pos=1+np.argsort(np.argsort(-s,axis=0,kind='stable'),axis=0)
                ip=np.searchsorted(ids,ix[0])
                for j,k in enumerate('RDABMU'):
                    pred.append(dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10],regola=k,IC=out[j,0],lordo=out[j,2],
                        primo=out[j,3],secondo=out[j,4],diversa=int(set(ix[0])!=set(ix[j])),pos1=pos[ip[0],j],pos2=pos[ip[1],j]))
            if g in ('FULL','05B','10B','15B'):print(m,g,len(rows),round(time.time()-t0,1),flush=True)
    for k,data in [('apprendimento',rows),('pronostici',pred)]:
        pd.DataFrame(data).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.13g')
for m in sys.argv[4:] or ['TR','USA','EU']:run(m)
