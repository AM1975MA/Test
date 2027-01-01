"""Ricostruzione delle osservazioni. Nessun campo di esito per decidere."""
import os
os.environ['FONTE']='tc/data/fonte'
from kr.inputs import bars
import conto as C
from conto import np,pd,D,O,save,ME,G,AREAS
RULE=['Z','IF','I','F','Debole','IF5','Rientro','Prudente','Lieve','Comune']
def market(m,u):
    d,names,o,h,l,c,v,div=bars(m)
    assert (u.ticker.to_numpy()==names).all()
    ix=d.get_indexer(C.dates);assert ix.min()>=0 and (np.diff(ix)==1).all()
    first=d.searchsorted('2024-06-01')
    mm={g:[] for g in G};used=[]
    sets={'FULL':np.ones(len(names),bool),**{g:u[g].to_numpy(bool) for g in G[1:]}}
    for k in range(1,len(G),2):assert np.array_equal(sets[G[k]],~sets[G[k+1]])
    for a in C.mo[24:-1]:
        last=ix[a-1]
        cand=[t for t in range(last,last-6,-1) if (t-first)%5==0]
        assert 1<=len(cand)<=2
        pending=set(G)
        for t in cand:
            s=slice(t-63,t+1)
            adv=np.nan_to_num(c[t-20:t+1]*v[t-20:t+1],nan=0.).mean(0)
            j=np.flatnonzero(adv>=1e6)
            j=j[np.argsort(-adv[j],kind='stable')]
            Ad=np.stack([z[s,j].T for z in (o,h,l,c,v)])
            Op,H,L,Cl,V=Ad
            with np.errstate(divide='ignore',invalid='ignore'):
                rr=(Cl+div[s,j].T)/c[t-64:t,j].T-1
            ok=(np.isfinite(Ad)&(Ad>0)).all((0,2))&((H*1.00001>=np.maximum(Op,Cl))&(L*.99999<=np.minimum(Op,Cl))&(H>=L)).all(1)&(np.isfinite(rr)&(rr>-1)).all(1)
            r=(1+rr[ok,-21:].astype('f').astype(float)).prod(1)-1
            j=j[ok]
            for g in sorted(pending):
                loc=np.flatnonzero(sets[g][j])[:20]
                if len(loc)<10 and t!=cand[-1]:continue
                pending.remove(g)
                n=len(loc);val=np.mean(r[loc]) if n>=10 else np.nan
                mm[g].append((val,n,int(last-t),d[t].strftime('%Y-%m-%d')))
                if n>=10:
                    used.append(dict(area=m,gruppo=g,mese=C.dates[a].strftime('%Y-%m'),indici=','.join(map(str,j[loc]))))
            if not pending:break
        assert not pending
    return mm,used
def strength(m):
    with np.load(f'tc/data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        i=pd.DatetimeIndex(raw['dates']).get_indexer(C.dates);assert min(i)>=0 and (np.diff(i)==1).all()
        c=raw['close'][i]
    div=C.E['div']
    r=np.where((c[1:]>0)&(c[:-1]>0),(c[1:]+div[1:])/c[:-1]-1,np.nan)
    r=np.clip(np.vstack([r[0]*np.nan,r]),-.4,.4)
    f=pd.DataFrame(np.sign(r)).rolling(21,min_periods=16).mean().to_numpy()
    p=np.expm1(pd.DataFrame(np.log1p(r)).rolling(21,min_periods=16).sum().to_numpy())
    return f,p
def scale(d,t,g):
    v=np.ones((len(RULE),len(C.dates)))
    for a in d.itertuples():
        for k,r in enumerate(RULE):
            if r=='Z' or not getattr(a,r):continue
            end=a.stop
            if r=='IF5':end=min(end,a.h+5)
            if r=='Rientro':
                pos=np.flatnonzero(t[a.h:end]>0)
                if len(pos):end=a.h+int(pos[0])
            assert a.h<end
            v[k,a.h:end]=.9 if r=='Lieve' else .75
    return v
def make():
    univers=pd.read_csv(D/'universo.csv')
    old=pd.read_parquet('tc/p10/caratteristiche.parquet',columns=['area','data','rialzi'])
    prev=pd.read_csv(D/'KR27.csv')
    data=[];names=[];chk=[]
    for m in AREAS:
        C.environment(m);u=univers.query('market==@m')
        mm,used=market(m,u);names+=used
        f,p=strength(m);t=C.mo[24:-1]-1;end=C.mo[25:]-1
        for g in G:
            ids,w=(C.W[g+'_Z_'+k] for k in ('ids','w'))
            def weighted(x):
                return np.sum(np.nan_to_num(x[np.arange(len(x))[:,None],np.minimum(ids,len(x[0])-1)])*w,axis=1)
            cont=weighted(f);mom=weighted(p)
            a=pd.DataFrame(mm[g],columns=['mercato','n','eta','segnale'])
            valid=a.mercato.notna();i=(a.mercato>0);weak=cont[t]<=0;both=i&weak
            a=a.assign(area=m,gruppo=g,mese=ME[24:],h=t,stop=end,chiusura=C.dates[t].strftime('%Y-%m-%d'),continuita=cont[t],momento=mom[t],
                I=i,F=weak&valid,IF=both,Debole=(~i)&weak&valid,IF5=both,Rientro=both,Prudente=both&(mom[t]<0),Lieve=both,Comune=weak&(np.array([v[0] for v in mm['FULL']])>0),
                stato=np.select([~valid,both,i,weak],['assente','IF','I_forte','Debole'],'Meno_forte'))
            assert (pd.to_datetime(a.segnale)<=pd.to_datetime(a.chiusura)).all() and (a.eta<=5).all()
            mult=scale(a,cont,g)
            a['durata_rientro']=[sum(mult[RULE.index('Rientro'),j:k]<1) for j,k in zip(t,end)]
            np.savez_compressed(D/f'{m}_{g}_scelte.npz',mult=mult,continuita=cont)
            data.append(a)
            if g=='FULL':
                hist=old[old.area==m].set_index('data').loc[C.dates[t]]
                np.testing.assert_allclose(cont[t],hist.rialzi,atol=1.e-12)
                recent=a.merge(prev[prev.area==m][['mese','InversioneF','h']],on=['mese','h'],validate='one_to_one')
                assert len(recent)==22
                chk.append(dict(area=m,decisioni=len(recent),precedenti=recent.InversioneF.sum(),attuali=recent.IF.sum(),coincidenti=(recent.IF==recent.InversioneF).sum(),variate=' '.join(recent.mese[recent.IF!=recent.InversioneF]),scarto_F=np.max(abs(cont[t]-hist.rialzi))))
    save(names,'selezioni',True)
    q=save(pd.concat(data,ignore_index=True),'azioni',True)
    assert len(q)==93*58
    a=save(chk,'concordanza');print(a.to_string(index=False))
    rows=[]
    for (m,g),b in q.groupby(['area','gruppo']):
        for k,z in [('2022-24',b.iloc[:36]),('2025-26',b.iloc[36:])]:
            rows.append(dict(area=m,gruppo=g,periodo=k,validi=z.mercato.count(),mesi=len(z),IF=z.IF.sum(),I=z.I.sum(),F=z.F.sum(),Debole=z.Debole.sum(),Prudente=z.Prudente.sum(),Comune=z.Comune.sum(),durata=z.loc[z.IF,'durata_rientro'].mean()))
    x=save(rows,'copertura',True);print(x[x.gruppo=='FULL'].to_string(index=False))
    b=x[x.gruppo!='FULL'].groupby(['area','periodo']).agg({'validi':['min','median','max'],'IF':['min','median','max'],'Comune':['median']})
    b.columns=['_'.join(v) for v in b.columns]
    print(b);save(b.reset_index(),'copertura_meta');save(x[x.gruppo=='FULL'],'copertura')
if __name__=='__main__':make()
