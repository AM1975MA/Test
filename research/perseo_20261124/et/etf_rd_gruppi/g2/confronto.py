"""Attribuzione condizionata alla stessa coppia eseguibile. Nessun nuovo fit."""
from base import *
def ladder():
    e,f,t=data('TR');div=e['div'].cumsum(0);op=e['op'];raw,_=panel(e)
    z=dict(np.load(P/'conti.npz'))
    d=dict(np.load(Q/'TR_FULL_Zq.npz'));a=d['a'];b=d['D_b'];h=d['h'];units=d['units']
    rows=[];ci=[];cash=[]
    def sigma(j):return raw[h[:,None]+np.arange(-60,0),j[:,None]].std(1)
    sa=sigma(a);sb=sigma(b);A=op[h-1,a];B=op[h-1,b]
    nav=z['c1_Z'][h-1]
    for sc in scs:
        rate,cap=(.0015,.1) if sc[0]=='c' else (.003,.01)
        day=h+int(sc[1]);u=day+5
        sell=op[day,a];buy=op[day,b]
        rx=op[u,a]+div[u,a]-div[day,a]-sell
        ry=op[u,b]+div[u,b]-div[day,b]-buy
        buyq=np.maximum(0,np.floor((units*A*(1-rate)-2)/(B*1.02*(1+rate))))
        # Stesse occasioni. Per il confronto a volatilità iniziale simile ridurre il lato più rischioso.
        target=np.minimum(units*A*sa,buyq*B*sb)
        def size(q,p,sd):return np.minimum(q,np.rint(np.nan_to_num(target/(p*sd).clip(min=1e-10))))
        old=size(units,A,sa);new=size(buyq,B,sb)
        sellfee=1+rate*sell*units
        exit=-units*rx-sellfee
        entry=buyq*ry-1-rate*buy*buyq
        derisk=-(units-old)*rx-np.where(units>old,1+rate*sell*(units-old),0.)
        newpart=new*ry-1-rate*buy*new
        transfer=exit+newpart-derisk
        add=entry-newpart
        matched=(old>0)&(new>0)&(sa>0)&(sb>0)
        ek=d['D_'+sc+'_trade']
        np.testing.assert_allclose(np.where(ek,exit+entry,0),d['D_'+sc+'_pnl'],atol=1.e-7)
        # Ipotesi indipendente dalla fattibilità del riacquisto, senza remunerazione della cassa.
        enough=units<=cap*np.minimum(e['vol'][day,a],e['med'][day,a])
        sale=d['D_want']&enough&e['ok'][day,a]&e['ok'][u,a]&(sell*units>sellfee)
        for tag in ['D','uscita','saldo']:
            active=sale if tag=='D' else sale&d['gate_'+tag]
            val=np.where(active,exit*1e4/nav,0)
            for k,mask in d.items():
                if not k.startswith('p_') or not mask.any():continue
                vv=val[mask]
                cash.append(dict(scenario=sc,metodo=tag,periodo=k[2:],n=mask.sum(),vendite=active[mask].sum(),
                    pb_nav=vv.mean(),senza_tre=np.sort(vv)[:-3].mean() if len(vv)>3 else np.nan))
        for kind in ['D','saldo']:
            w=ek if kind=='D' else ek&d['gate_saldo']
            total=(w*(exit+entry))*1e4/nav
            mat=np.stack([exit,entry,derisk,transfer,add],axis=1)*1e4/nav[:,None]
            mat[~w]=0
            mat[~matched,2:]=0
            mat=np.c_[mat,np.where(matched,0,total)]
            np.testing.assert_allclose(mat[:,2:].sum(1),total,atol=1e-7)
            for k,mask in d.items():
                if not k.startswith('p_') or not mask.any():continue
                q=mask&w
                rr=np.abs((old*A*sa-new*B*sb)/np.maximum(target,1e-10))
                x=mat[mask]
                keep=mask&matched&w
                gap=np.median(rr[keep]) if keep.any() else np.nan
                rows.append(dict(scenario=sc,metodo=kind,periodo=k[2:],n=mask.sum(),cambi=q.sum(),appaiati=keep.sum(),
                    mediana_divario_rischio=gap,netto=total[mask].mean(),**dict(zip(['vendita','acquisto','riduzione','scelta','aggiunta','non_appaiati'],x.mean(0)))))
                if kind=='D' and k in ('p_intero','p_ordinari22','p_forti13','p_2022-24'):
                    lo,hi,p=simband(np.c_[x,total[mask]])
                    for j,tag in enumerate(['vendita','acquisto','riduzione','scelta','aggiunta','non_appaiati','netto']):
                        ci.append(dict(scenario=sc,periodo=k[2:],voce=tag,inf=lo[j],sup=hi[j],p=p[j]))
    save(cash,'cassa');save(rows,'alternativa');save(ci,'alternativa_bande')
if __name__=='__main__':ladder()
