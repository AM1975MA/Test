"""F10. Ripetere ogni prefisso rimuovendo un solo intervento."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from criteri import G
from motore import prepara
assert __debug__
P,F,A,B,U,V=map(Path,sys.argv[1:7])
V.mkdir(exist_ok=True,parents=True);U.mkdir(exist_ok=True,parents=True)
for m in sys.argv[7:] or ['TR','USA','EU']:
    start=time.time()
    with np.load(P/f'run/{m}_piani.npz') as z:d=dict(z)
    with np.load(F/f'{m}_mercato.npz') as z:e=dict(z)
    days,mo,bm=e['days'],e['mo'],int(e['bm'])
    arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
    sim=prepara(e,arrays,e['vol'])
    rows=[];totals=[];out={};fills={}
    with ExitStack() as st:
        def read(root,s):return st.enter_context(np.load(root/f'{m}_{s}.npz'))
        nav,ordini,piani=[read(B,s) for s in ('nav','ordini','piani')]
        Z=read(A,'piani');scelte=pd.read_csv(B/f'{m}_decisioni.csv')
        H=read(F,'nav')
        for g in G:
            mode,br,cp,shock=(d[g+'_'+k] for k in ['mode','br','cap','shock'])
            with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
            dist=base if br.all() else np.where(br[:,None],base,.055)
            yh=H[f'lungo_{g}_c1_H']
            who=scelte[scelte.gruppo==g].sort_values('t').F.values
            refs={'J':Z[g+'_Z_q'],'G':piani[g+'_J_q'],'F':piani[g+'_J_q']}
            for k,q0 in refs.items():
                kk=f'lungo_{g}_c1_{k}';y=nav[kk];o=ordini[kk]
                ids,w,q=[piani[f'{g}_{k}_{tag}'] for tag in ('ids','w','q')]
                for t,(a,b) in enumerate(zip(mo,mo[1:])):
                    if k=='F' and who[t] not in ('G','E'):continue
                    delta=np.flatnonzero((q[a:b]!=q0[a:b]).any(1))
                    if not len(delta):continue
                    first=a+delta[0];mod=q.copy()
                    mod[a:b]=q0[a:b]
                    y0,o0,logs,c=sim(m,ids,w,mode,dist,cp,0,b,lag=1,bp=15,slip=10,intere=1,volume=.1,shock=shock,variante='E',vincolo='J',quote=mod,bm=bm)
                    np.testing.assert_array_equal(y0[:first+2],y[:first+2])
                    np.testing.assert_array_equal(o0[o0['day']<=first],o[o['day']<=first])
                    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6 and y0.min()>0
                    rr=lambda v:100*(v[b]/v[a]-1.)
                    label=f'{g}_{k}_{t}'
                    out[label]=y0[a:b+1];fills[label]=o0[o0['day']>=a]
                    rows.append(dict(area=m,gruppo=g,regola=k,t=t,mese=str(days[a])[:7],EJ=rr(yh),forte=int(yh[b]/yh[a]>=1.1),
                       con_intervento=rr(y),senza_intervento=rr(y0),effetto=rr(y)-rr(y0),scarto_precedente=rr(y0)-rr(yh),saldo_iniziale=y[a],
                       differenza_valuta=y[b]-y0[b],movimenti=len(fills[label]),prefisso_verificato=int(first+2),primo=str(days[first])[:10],fase='inizio' if t<47 else 'dic23' if t==47 else 'dal24'))
            if g in ('FULL','05B','10B','15B'):print(m,g,len(rows),round(time.time()-start,1),flush=True)
    df=pd.DataFrame(rows)
    df.to_csv(U/f'{m}_attribuzione.csv',index=False,float_format='%.13g')
    df.query("gruppo=='FULL'").to_csv(V/f'attribuzione_{m}.csv',index=False,float_format='%.10g')
    np.savez_compressed(U/f'{m}_nav.npz',**out);np.savez_compressed(U/f'{m}_ordini.npz',**fills)
    for (g,k,fase),d1 in df.groupby(['gruppo','regola','fase']):
        f1=d1[d1.forte==1]
        totals.append(dict(area=m,gruppo=g,regola=k,fase=fase,mesi=len(d1),favorevoli=(d1.effetto>1e-8).sum(),pari=(abs(d1.effetto)<=1e-8).sum(),
          effetto_medio=d1.effetto.mean(),mesi_forti=len(f1),effetto_forti=f1.effetto.mean(),movimenti=d1.movimenti.sum(),saldi_confrontati=d1.prefisso_verificato.sum()))
    pd.DataFrame(totals).to_csv(V/f'controlli_interventi_{m}.csv',index=False,float_format='%.10g')
    print(m,'OK',len(rows),flush=True)
