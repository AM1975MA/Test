"""Quanto cambia il risultato togliendo un solo rinvio a previsioni ferme."""
from scenari import *
def main():
    m='TR';g='FULL';configure();e=area(m);fac=factories();fast,_,_=cover(e,g,fac);mo=e['mo']
    a=load(R/'TR_FULL_eventi.npz');x=load(R/'TR_FULL_scenari.npz');st=load(R/'TR_FULL_stime.npz')
    t0=load(R/'TR_conto.npz');t1=load(R/'TR_robusto.npz');rows=[];summary=[]
    for sc in CAL:
        z=metric(t0[sc+'Z'],mo)
        for tag in ['ML','G8','R','U']:
            src=t0 if tag in ['G8','ML'] else t1
            take=(st if tag in ['G8','ML'] else x)[tag]>0
            y,o,c=fast(sc,swapplan(a,take));verify(y,o,src[sc+tag],src[sc+tag+'o']);v=metric(y,mo)
            for i in np.flatnonzero(take):
                sel=take.copy();sel[i]=False
                w,_,_=fast(sc,swapplan(a,sel));h=a['h'][i]
                np.testing.assert_array_equal(y[:h+S[sc][0]+1],w[:h+S[sc][0]+1])
                u=metric(w,mo)
                rows.append(dict(scenario=sc,modello=tag,id_evento=i+1,data=e['days'][h],vantaggio_locale_pb=x[sc][i],
                    **{'con_'+k:v[k] for k in v},**{'senza_'+k:u[k] for k in u}))
            r=pd.DataFrame(rows);r=r[(r.scenario==sc)&(r.modello==tag)]
            summary.append(dict(scenario=sc,modello=tag,n=len(r),ord22=v['ord22'],forti=v['forti'],stallo=v['stallo'],
                  minimo22=r.senza_ord22.min(),massimo22=r.senza_ord22.max(),minimo13=r.senza_forti.min(),massimo13=r.senza_forti.max(),
                  stallo_min=r.senza_stallo.min(),stallo_max=r.senza_stallo.max(),saldo_min=r.senza_finale.min(),saldo_max=r.senza_finale.max(),
                  perde_vantaggio22=((r.senza_ord22<=z['ord22'])&(v['ord22']>z['ord22'])).sum(),
                  perdite13_evitate=((r.senza_forti>=z['forti'])&(v['forti']<z['forti'])).sum(),
                  negativa22=((r.senza_ord22<0)&(v['ord22']>0)).sum()))
    save(rows,'TR_rimozioni',True);save(summary,'incidenza')
if __name__=='__main__':main()
