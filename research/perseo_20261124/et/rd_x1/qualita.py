from uscita import dati,P,Q
from regole import campi,Regola,quattro
from criteri import G,S
from capienza import retro
import numpy as np,pandas as pd
assert __debug__
audit=[];missing=[];prova=[];instrument=[]
for m in ('TR','USA','EU'):
    d=dati(m)
    with np.load(f'sim8/{m}_mercato.npz') as z:e=dict(z)
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:names=ar['names']
    ul=pd.read_csv('tmp8/data/W17/privato/universo.csv')
    ul=ul[ul.market==m].set_index('ticker').loc[names]
    with np.load(f'sim13r/{m}_piani.npz') as z:
        plans={g:tuple(z[g+'_Z_'+k] for k in ['ids','w','q']) for g in G}
    mo=e['mo'];n,N=e['op'].shape
    r,adv=campi(e);mix=quattro(plans,mo,N)
    ok=e['ok'];days=e['days']
    logs=pd.read_csv(Q/f'eventi_{m}.csv')
    for s in S:
        ss=logs[(logs.regola=='X')&(logs.scenario==s)]
        # Riapplicare il selettore con soli prefissi e saldi che determinano la stessa domanda.
        for v in ss.itertuples():
            k,h,j=int(v.k),int(v.h),int(v.fonte)
            ids,w,q=plans['FULL']
            tar={int(i):x for i,x in zip(ids[h],w[h]) if i<N and x>0}
            if v.frazione<1:
                sub=dict(bm=e['bm'],pc=e['pc'][:k+1],med=e['med'][:k+1])
                # Riga h di ADV costruita nuovamente senza la seduta h.
                if h>=21:
                    op=e['op'][h-21:h];vol=e['vol'][h-21:h]
                    tmp=np.where(ok[h-21:h]&(vol>0)&np.isfinite(vol),op*vol,0).mean(0)
                    np.testing.assert_allclose(adv[h],tmp,atol=.01,rtol=1.e-7)
                rule=Regola('X',sub,np.ones(N,bool),r[:h],adv[:h+1])
                alt,ratio=rule.candidato(h,k,tar,j,v.richiesto-v.capienza)
                assert alt==v.replica
                if alt>=0:
                    assert adv[h,alt]>=1e6 and ratio<=.50
                    assert np.isfinite(r[h-63:h,alt]).all()
        for name in ['Z','X','Y','C','I','D','ETF']:
            tag=name+'_'+s;o=d[tag+'_o']
            js,ix=np.unique(o['id'],return_inverse=True)
            pos=np.zeros((n,len(js)));np.add.at(pos,(o['day']+1,ix),o['qty'])
            pos=pos.cumsum(0);mv=pos*e['op'][:,js]
            ix0,ix1=np.where((pos>0)&~ok[:,js])
            for i,j in zip(ix0,ix1):
                missing.append((m,name,s,str(days[i])[:10],names[js[j]],100*mv[i,j]/d[tag][i],ok[i].sum(),N))
            for j in js:
                instrument.append((m,name,s,names[j],ul.symbol.iloc[j],ul.motivo.iloc[j],ul.listing.iloc[j]))
            # Stress su giornate prive di apertura. Nessuna riscrittura del conto.
            calo=np.where(ok[:,js],0,mv).sum(1)*.10
            stress=d[tag]-calo
            audit.append(dict(area=m,regola=name,scenario=s,assenti=len(ix0),quota_massima_pct=1000*np.max(calo/d[tag]),
                dd_meno10=100*np.min(stress/np.maximum.accumulate(stress)-1),usati=len(js),
                controllo_testo=int(ul.motivo.iloc[js].str.contains('leverag|inverse|2x|3x|short daily',case=False,na=False).sum())))
    for l in [.1,.01]:
        lim=retro(e,l)
        for t in (36,48,72):
            cut=mo[t]
            start={key:v[:cut] for key,v in e.items() if key in ['op','vol','ok','div','med']}
            x,y=campi(start)
            np.testing.assert_array_equal(x,r[:cut]);np.testing.assert_array_equal(y,adv[:cut])
            np.testing.assert_array_equal(retro(start,l),lim[:cut])
            pp={g:tuple(a[:cut] for a in b) for g,b in plans.items()}
            assert quattro(pp,mo[mo<cut],N)==mix[:cut]
            prova.append((m,t,cut,l))
pd.DataFrame(missing,columns='area regola scenario giorno chiave quota_pct aperture catalogo'.split()).to_csv(Q/'aperture_assenti.csv',index=False)
pd.DataFrame(instrument,columns='area regola scenario id simbolo descrizione listing'.split()).to_csv(Q/'strumenti.csv',index=False)
pd.DataFrame(audit).to_csv(P/'qualita.csv',index=False,float_format='%.10g')
pd.DataFrame(prova,columns='area mese sedute limite'.split()).to_csv(P/'ricalcolo.csv',index=False)
print('Verifiche dei prefissi',len(prova),'casi da controllare per nome',sum(x['controllo_testo'] for x in audit))
