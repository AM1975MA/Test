"""Diagnosi successiva ai primi esiti. Rimuove interventi, mai date o titoli dall'universo."""
from sim38 import *
def single(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:
        ix=ar['ix'];signal=azione(ar['prev'][8],1,5,0)
    # Replica continua con e senza interventi. Esclude a turno tutti gli interventi sulla stessa linea.
    def run(sig):
        pl=applica(b[2],sig,ix,a['alt'],end)
        v,f,*_=w.run(m,'BP',pl,end,'cap_rit')
        assert z['keep'][f['id']].all()
        return metric(v,days),f,v
    base,orig,v=run(signal*0)
    main,orders,nav=run(signal)
    idx,c=np.where(signal>0);t=ix[idx];sel=signal[idx,c];alt=a['alt'][idx];oldid=b[2][0][t,c]
    held=[];bought=[]
    for j,u in enumerate(t):
        k=u+1;enddate=min(u+5,ix[idx[j]+1] if idx[j]+1<len(ix) else end-1)
        held.append(orders['qty'][(orders['id']==oldid[j])&(orders['day']<k)].sum()>0)
        bought.append(((orders['id']==alt[j])&(orders['day']>=k)&(orders['day']<=enddate)&(orders['qty']>0)).any())
    years=np.array(days[t].year);rows=[];seen={}
    for tag,values in [('origine',oldid),('alternativa',np.where(sel==2,alt,-1)),('anno',years)]:
        for i,u in enumerate(np.unique(values[values>=0])):
            flag=values==u
            key=tuple(idx[flag])
            if key not in seen:
                new=signal.copy();new[idx[flag]]=0
                met,f,vv=run(new);k=t[flag].min()+1
                assert np.array_equal(vv[:k+1],nav[:k+1]) and np.array_equal(f[f['day']<k],orders[orders['day']<k])
                seen[key]=met
            metrics=seen[key]
            rows.append([m,g,tag,u if tag=='anno' else i+1,flag.sum(),*metrics.values(),metrics['Calmar']-base['Calmar'],metrics['Sortino']-base['Sortino']])
    summary=[m,g,len(t),sum(sel==2),len(np.unique(alt[sel==2])),sum(held),sum(np.array(bought)&(sel==2)),sum(years<2025),len(seen),hashlib.sha256(nav.tobytes()+orders.tobytes()).hexdigest()]
    print(*summary[:9],flush=True);return rows,summary
if __name__=='__main__':
    out,summary=zip(*batch(single))
    df=pd.DataFrame(sum(out,[]),columns='area gruppo omissione indice revisioni CAGR maxDD Calmar Sortino vsRel_Calmar vsRel_Sortino'.split())
    df.to_csv(Q/'blocchi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    salva('blocchi',df[df.gruppo=='FULL'])
    r=pd.DataFrame(summary,columns='area gruppo interventi cambi alternative_distinte detenuti acquisti_alternativa pre2025 conti impronta'.split())
    u=pd.read_csv(Q/'controllo_omissioni.csv')
    assert np.array_equal(r.impronta,u.impronta)
    salva('concentrazione',r.drop(columns='impronta'))
