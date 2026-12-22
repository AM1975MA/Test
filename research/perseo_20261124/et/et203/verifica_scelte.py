"""ET203 · Ricostruzione delle proposte dalle fonti comuni, separata dal generatore.
Dalla cartella lab eseguire python et203/verifica_scelte.py.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
sys.path.insert(0,str(Path.cwd()))
from prova.rettifiche import carica
T=Path('tmp203')
O=Path('et203/out')
M=('TR','EU','USA')
V='ABCDQ'

def archivi(m,tickers):
    root=Path('inputs/Perseo_F29')
    files=sorted((root/'frozen/project/u76/results'/m).glob('CANDIDATI_*.csv.gz'))
    orig=pd.concat([pd.read_csv(x) for x in files],ignore_index=True)
    assert (orig.known<orig.date).all() and (orig.score_date<orig.date).all()
    if m=='EU':
        local=pd.read_csv(root/'results/calendar_eu.csv.gz')
        assert (local.last_local_session<local.date).all()
        orig=pd.concat([local,orig.loc[~orig.date.isin(local.date)]],ignore_index=True)
    orig=orig.loc[orig.eligible & orig['rank'].notna() & orig.ticker.isin(tickers)]
    bymonth={}
    for stamp,g in orig.groupby('date'):
        assert g.ticker.is_unique
        bymonth[stamp[:7]]=(stamp,tickers.get_indexer(g.sort_values(['rank','ticker']).ticker))
    return bymonth

def previsioni():
    parts=[pd.read_csv(x,usecols=['market','date','ticker','ok']) for x in sorted(Path('et119/out').glob('forecast*.gz'))]
    f=pd.concat(parts,ignore_index=True)
    assert f.ok.sum()==84278 and not f.duplicated(['market','date','ticker']).any()
    return {(m,t):g.set_index('ticker').ok for (m,t),g in f.groupby([f.market,f.date.str[:7]])}

def universo(m):
    base=np.load(f'tmp/mask_{m}.npy')
    return np.vstack([base[70:100],base[170:200],base[270:300],np.ones(base.shape[1],bool)])

def scarti(righe,prezzi):
    """Verificare gli esiti solo dopo aver congelato le scelte, senza sostituire codici con buchi."""
    dates=pd.DatetimeIndex(prezzi['dates'])
    observed=prezzi['observed']
    op=prezzi['O']
    out=[]
    for evento in righe:
        k,old,new=evento['k'],evento['originale'],evento['alternativa']
        in_range=k+20<len(dates)
        side=[bool(in_range and observed[k,j] and observed[k+20,j]) for j in (old,new)]
        r=[op[k+20,j]/op[k,j]-1 if ok else np.nan for ok,j in zip(side,[old,new])]
        if all(side):assert np.isfinite(r).all()
        out.append({**evento,'scadenza':dates[k+20].date() if in_range else None,
            'maturo':in_range,'esitoA':side[0],'esitoNuovo':side[1],
            'rA':r[0],'rNuovo':r[1],'delta':r[1]-r[0]})
    return out


def riepilogo(righe):
    f=pd.DataFrame(righe)
    f.to_csv(T/'cambi.csv',index=False,float_format='%.12g')
    dati=[];sensi=[]
    for m in M:
        for v in ['C','D']:
            for gruppo in ['catalogo','panieri']:
                g=f.loc[(f.area==m)&(f.variante==v)&((f.j==90) if gruppo=='catalogo' else (f.j<90))]
                distinti=g.drop_duplicates(['k','originale','alternativa'])
                valid=g.dropna(subset=['delta'])
                x=valid.delta
                assert len(valid)==int((g.esitoA&g.esitoNuovo).sum())
                agg=valid.groupby('j').delta.mean()
                date=valid.groupby('k').delta.mean()
                for motivo,sub in [('tutte',valid),('solo_candidato_nuovo',valid[~valid.giaPresente]),
                                   ('proposta_compatibile',valid[~valid.conflitto]),('riscontro_B',valid[valid.effettoLista])]:
                    z=sub.delta
                    sensi.append(dict(area=m,variante=v,gruppo=gruppo,misura=motivo,n=len(z),
                        delta=z.mean(),mediana=z.median(),migliore=z.max(),peggiore=z.min(),
                        senzaMigliore=z.sort_values().iloc[:-1].mean(),senzaPeggiore=z.sort_values().iloc[1:].mean(),
                        senzaEstremi=z.sort_values().iloc[1:-1].mean()))
                dati.append(dict(area=m,variante=v,gruppo=gruppo,sostituzioni=len(g),
                    uniche=len(distinti),esitiUnici=distinti.delta.count(),deltaUnici=distinti.delta.mean(),
                    nonMature=int((~g.maturo).sum()),mancaA=int((g.maturo&~g.esitoA).sum()),
                    mancaNuovo=int((g.maturo&~g.esitoNuovo).sum()),nonValutabili=len(g)-len(valid),
                    valutabili=len(valid),rA=valid.rA.mean(),rNuovo=valid.rNuovo.mean(),
                    delta=x.mean(),mediana=x.median(),migliori=sum(x>1e-12),pari=sum(abs(x)<=1e-12),
                    peggiori=sum(x< -1e-12),date=len(date),mediaDate=date.mean(),panieriValidi=len(agg),
                    medianaPanieri=agg.median(),panieriFavorevoli=sum(agg>1e-12)))
    pd.DataFrame(sensi).to_csv(O/'scelte_sensibilita.csv',index=False,float_format='%.12g')
    pd.DataFrame(dati).to_csv(O/'scelte_esiti.csv' ,index=False,float_format='%.12g')


def processo(m,fc,verifica=True):
    p=np.load(f'tmp/prices_{m}.npz')
    d=pd.DatetimeIndex(p['dates'])
    tick=pd.Index(p['tickers'][:-2]);n=len(tick)
    fam=pd.read_csv(f'tmp/families_{m}.csv').set_index('ticker').loc[tick,'family'].to_numpy()
    stat=universo(m)
    ordini=archivi(m,tick)
    raw=carica(m);cal=pd.DatetimeIndex(raw['dates'])
    assert np.array_equal(tick,raw['names'])
    prima=np.load(f'tmp202b/lista_{m}.npz')
    assert np.array_equal(d,prima['dates']) and np.array_equal(tick,prima['tickers'])
    ks=prima['ks']
    # Le sospensioni conservano lo stato dell'ultima lettura, anche se il permesso di acquisto è zero.
    lista=prima['stato'][:,1]
    ref=np.load(f'tmp202b/coppie_{m}_0.npz')
    ix=ref['ix'];e0=np.flatnonzero(d[ix]>='2024')[0]
    assert e0>0 and np.array_equal(ix,np.flatnonzero(p['events'][:-1]))
    a=ref['N'][:91,:,:2].astype(int)
    coppie=np.broadcast_to(a,(2,*a.shape)).copy()
    conti=[];eventi=[];audit=[]
    for e in range(e0,len(ix)):
        k=ix[e];t=d[k]
        w=np.searchsorted(ks,k,side='right')-1
        assert w>=0 and d[ks[w]]<=t
        b=lista[w]
        mese=t.strftime('%Y-%m')
        stamp,ranked=ordini[mese]
        assert pd.Timestamp(stamp)<=t
        puo=fc[m,mese].reindex(tick)
        assert not puo.isna().any()
        ok=puo.to_numpy(bool)
        h=cal.get_loc(t)
        assert cal[h-1]<t and cal[h-1]==d[k-1]
        adv=pd.DataFrame(raw['close'][h-63:h]*raw['volume'][h-63:h]).median().fillna(0.)
        rank=np.full(n,n+1)
        rank[ranked]=np.arange(len(ranked))
        ordine=pd.DataFrame(dict(indice=np.arange(n),rango=rank,volume=adv)).loc[ok].sort_values(
            ['rango','volume','indice'],ascending=[True,False,True]).index.to_numpy()
        for j in range(91):
            validi=ordine[stat[j,ordine]]
            proposta=a[j,e].tolist()
            primaA=a[j,e-1].tolist()
            assert len(set(proposta))==2 and max(proposta)<n
            assert np.all(stat[j,proposta]) and ok[proposta].all()
            assert fam[proposta[0]]!=fam[proposta[1]]
            for v,label in enumerate('CD'):
                vincitori=coppie[v,j,e-1].tolist()
                mantiene={codice:vincitori[i] for i,codice in enumerate(primaA) if codice in proposta}
                assegnati=mantiene.copy()
                nuovi=[codice for codice in proposta if codice not in mantiene]
                protetti=list(mantiene.values())
                out=sum(not b[z] for z in protetti)
                fuori=sum(not ok[z] for z in protetti)
                lato=sum(primaA.index(z)!=proposta.index(z) for z in mantiene)
                cambi=deroghe=assenti=senzaLista=conflitti=riusi=0
                for codice in nuovi:
                    impediti={fam[z] for z in assegnati.values()}
                    if len(nuovi)==2 and codice==nuovi[0]:
                        impediti.add(fam[nuovi[1]])
                    liberi=validi
                    for y in impediti:liberi=liberi[fam[liberi]!=y]
                    # La proposta A resta prima fra i compatibili, anche se il rango è più basso.
                    if fam[codice] not in impediti:
                        liberi=np.r_[codice,liberi[liberi!=codice]]
                    else:conflitti+=1
                    assert len(liberi)>0
                    ammessi=liberi[b[liberi]]
                    if not len(ammessi):senzaLista+=1
                    if label=='C':
                        preferito=ammessi[0] if len(ammessi) else liberi[0]
                        deroghe+=int(not len(ammessi))
                    else:
                        preferito=liberi[int(len(liberi)>1 and not b[liberi[0]] and b[liberi[1]])]
                    audit.append([j+91*(2+v),e,k,proposta.index(codice),codice,liberi[0],preferito,len(liberi),
                        int(b[liberi[0]]),int(b[preferito]),int(not len(ammessi)),int(np.where(liberi==preferito)[0][0])])
                    assegnati[codice]=preferito
                    assenti+=int(not b[preferito])
                    if codice!=preferito:
                        cambi+=1
                        riusi+=int(preferito in vincitori)
                        eventi.append(dict(area=m,variante=label,j=j,data=t.date(),k=k,lato=proposta.index(codice)+1,
                            originale=codice,alternativa=preferito,primoCompatibile=liberi[0],
                            effettoLista=preferito!=liberi[0],conflitto=liberi[0]!=codice,
                            giaPresente=preferito in vincitori,lettura=d[ks[w]].date(),
                            A_inB=bool(b[codice]),nuovo_inB=bool(b[preferito])))
                scelti=[assegnati[z] for z in proposta]
                assert fam[scelti[0]]!=fam[scelti[1]]
                assert set(protetti).issubset(scelti)
                assert all(stat[j,scelti])
                if not nuovi:assert set(scelti)==set(vincitori)
                coppie[v,j,e]=scelti
                conti.append(dict(area=m,variante=label,j=j,k=k,nuovi=len(nuovi),conferme=len(protetti),
                    conservatiFuoriB=out,conservatiFuoriDisponibili=fuori,scambiLato=lato,conflitti=conflitti,
                    deroghe=deroghe,nessunAmmesso=senzaLista,ingressiFuoriB=assenti,ingressiModificati=cambi,
                    riusoTitolare=riusi,diversoA=int(set(scelti)!=set(proposta)),
                    ricambio=int(set(scelti)!=set(vincitori)),ricambioA=int(set(proposta)!=set(primaA))))
    if verifica:
        eventi_salvati=pd.read_csv(T/f'eventi_{m}.csv').to_numpy()
        np.testing.assert_array_equal(sorted(audit),sorted(eventi_salvati.tolist()))
        nuova=np.load(T/f'coppie_{m}_0.npz')
        np.testing.assert_array_equal(ix,nuova['ix'])
        block=nuova['N'].reshape(5,91,len(ix),14)
        np.testing.assert_array_equal(block[0],ref['N'][:91])
        np.testing.assert_array_equal(block[1],ref['N'][182:])
        for r in range(2,5):np.testing.assert_array_equal(block[r,:,:e0],block[0,:,:e0])
        diff=np.argwhere(coppie!=block[2:4,:,:,:2])
        if len(diff):
            v,j,e,l=diff[0]
            raise ValueError((m,'CD'[v],j,d[ix[e]],l,coppie[v,j,e],block[v+2,j,e,:2]))
        same=(block[2:4,:,:,:2]==block[0,None,:,:,:2]).all(-1)
        np.testing.assert_array_equal(block[2:4][same],np.broadcast_to(block[0],block[2:4].shape)[same])
    print(m,len(conti),'piani C e D',len(eventi),'proposte deviate',flush=True)
    return conti,scarti(eventi,p)

def totale(righe):
    x=pd.DataFrame(righe)
    x['gruppo']=np.where(x.j==90,'catalogo','panieri')
    out=[]
    for (m,v,g),r in x.groupby(['area','variante','gruppo'],sort=False):
        counts=r.drop(columns=['area','variante','gruppo','j','k']).sum().to_dict()
        assert counts['nuovi']+counts['conferme']==2*len(r)
        assert counts['ricambio']<=counts['ricambioA']
        out.append(dict(area=m,variante=v,gruppo=g,panieri=r.j.nunique(),piani=len(r),**counts,
            medianaPianiDiversi=r.groupby('j').diversoA.sum().median()))
    pd.DataFrame(out).to_csv(O/'scelte_piani.csv',index=False,float_format='%.12g')

def main():
    fc=previsioni();piani=[];cambi=[]
    for m in M:
        a,b=processo(m,fc)
        piani.extend(a);cambi.extend(b)
    totale(piani)
    riepilogo(cambi)
if __name__=='__main__':main()

