"""Ripartenze diagnostiche dallo stato di Z. Le finestre non si concatenano."""
from base import *
def result():
    e=area('TR')
    run,ids,w,q=sim(e,'FULL')
    d={**load(PR/'TR_base.npz'),**load(PR/'TR_test.npz')}
    rows=[]
    for sc in ['c1','c2']:
        lag=int(sc[1]);mo=e['mo']
        z=d[sc+'Z']
        for k in ['I150','G6B','R','L']:
            alt=d[k+'_q'];cont=d[sc+k]
            for i,(l,r) in enumerate(zip(mo[:-1],mo[1:])):
                b=max(0,l-lag);u=r-lag
                qq=q.copy();qq[b:u]=alt[b:u]
                n=np.any(qq[b:u]!=q[b:u],axis=1).sum()
                y,o=run(sc,qq)
                np.testing.assert_array_equal(y[:l+1],z[:l+1])
                o0=d[sc+'Zo']
                np.testing.assert_array_equal(o[o['day']<l],o0[o0['day']<l])
                x=cont[r]/cont[l];v=y[r]/y[l];c=z[r]/z[l]
                if not n:np.testing.assert_array_equal(z[:r+1],y[:r+1])
                rows.append(dict(sc=sc,mod=k,mese=months[i],blocco=13 if M13[i] else 22 if M22[i] else 47,
                     sedute_diverse=n,Z_pct=100*(c-1),continuo_pct=100*(x-1),locale_pct=100*(v-1),
                     delta_pp=100*(x-c),piano_pp=100*(v-c),pregresso_interazioni_pp=100*(x-v),
                     delta_pb=1e4*np.log(x/c),piano_pb=1e4*np.log(v/c),pregresso_interazioni_pb=1e4*np.log(x/v)))
    s=pd.DataFrame(rows)
    save(s,'ripartenze_TR')
    res=[]
    for (sc,k,g),a in s.groupby(['sc','mod','blocco']):
        lower=a.delta_pp< -1e-8
        down=a.piano_pp< -1e-8
        res.append(dict(sc=sc,mod=k,mesi=g,comuni=int((a.sedute_diverse==0).sum()),perdite=lower.sum(),
            perdite_senza_variazione=(lower&(a.sedute_diverse==0)).sum(),perdite_locali=down.sum(),peggiori_in_entrambi=(lower&down).sum(),
            locali_positivi=(a.piano_pp>1e-8).sum(),piano_medio_pb=a.piano_pb.mean(),residuo_medio_pb=a.pregresso_interazioni_pb.mean(),
            delta_medio_pb=a.delta_pb.mean(),minimo_delta_pp=a.delta_pp.min(),minimo_piano_pp=a.piano_pp.min()))
    save(res,'ereditato')
if __name__=='__main__':result()
