"""Date, copertura, sensibilità alle code e rendimento del gruppo del titolare."""
from analisi import *
from dati import data
def diagnostics(m):
    e,f,_=data(m);d=read(m,'FULL');sel=parts(m,d)
    X=d['X'];hh=d['h'];k=d['K']
    p=d['pred0'];j=np.arange(len(hh))
    valid=np.arange(12)[None,:]<k[:,None]
    def best(x):return np.where(valid,x,-np.inf).argmax(1)
    mom=best(X[:,:,3]);rep=X[:,:,31].astype(int)
    old=np.roll(rep[j,mom],1)
    with np.load(P/(m+'_mappa.npz')) as w:lab=w['labels']
    prev=lab[j,f[old]];use=d['use0']&(hh+7<len(e['days']))
    replace=(prev<0)|(np.roll(k,1)==0)|~e['ok'][hh-1,old]
    prev=np.where(replace,mom,prev);u=j[use];cur=prev[u]
    dates=e['days'].astype('datetime64[M]')
    out=[]
    for lag in (1,2):
        t=hh[u];end=t+lag+5;Y=d['Y'][u,:,lag-1]
        q=np.arange(len(u))
        group=best(p[:,:,1])[u];g0=best(p[:,:,0])[u]
        a=1e4*Y[q,group];b=1e4*Y[q,g0];inc=1e4*Y[q,cur];mean=1e4*Y.sum(1)/k[u]
        with np.load(P/(m+'_c'+str(lag)+'_pnl.npz')) as v:pnl=v['pnl'][:,5]
        for tag in ['intero','2022-24']+(['ordinari22','forti13'] if m=='TR' else []):
            for cut,v in [('tutte',np.ones(len(u),bool)),('solo_stesso_mese',dates[t]==dates[end]),
                      ('senza_mancanti',d['M'][u,:,lag-1].sum(1)==0),('stessa_data_c1_c2',dates[t]==dates[t+7])]:
                h=v&sel[tag][u];n=h.sum()
                if not n:continue
                raw=np.c_[a-inc,a-mean,mean-inc,a-b,pnl][h]
                l,r,pr=simband(raw)
                row=dict(area=m,periodo=tag,ritardo=lag,selezione=cut,n=n,mesi=len(np.unique(dates[t[h]])))
                for i,key in enumerate(['gruppo','sopra_media','debolezza','vs_base','netto']):
                    x=raw[:,i];row.update({key:x.mean(),key+'_lo':l[i],key+'_hi':r[i],key+'_mediana':np.median(x),
                       key+'_senza3':np.sort(x)[:-3].mean() if n>3 else np.nan})
                out.append(row)
    return out
def stability():
    info=pd.read_csv('g1/periodi.csv');cost=pd.read_csv('g1/cambi.csv');risk=pd.read_csv('g1/rischio_panieri.csv')
    rec=[]
    for m in ['TR','USA','EU']:
      for tag,lab in [('intero','intero'),('2022-24','2022-24')]:
        for sc in ['c1','c2','s1','s2']:
            a=info[(info.gruppo!='FULL')&(info.area==m)&(info.orizzonte=='5c'+sc[1])&(info.periodo==tag)].set_index('gruppo')
            b=cost[(cost.gruppo!='FULL')&(cost.area==m)&(cost.periodo==tag)&(cost.scenario==sc)].pivot(index='gruppo',columns='metodo',values='G_meno_metodo')
            r=risk[(risk.gruppo!='FULL')&(risk.area==m)&(risk.periodo==tag)].set_index('gruppo')
            assert len(a)==len(b)==len(r)==30
            joint=(a.delta>0)&(a.riduzione_pct>0)
            rec.append(dict(area=m,periodo=tag,scenario=sc,metà=len(a),aumentaIC=(a.delta>0).sum(),errore_minore=(a.riduzione_pct>0).sum(),
               entrambi=joint.sum(),vs_hold=(b.H>0).sum(),vs_costo=(b.C>0).sum(),vs_vol=(b.V>0).sum(),vs_mom=(b.M>0).sum(),vs_base=(b.B>0).sum(),
               tutti=(joint&((b[['H','C','V','M','B']]>0).all(1))).sum(),
               rischio_gruppi=(r.differenza>0).sum(),rischio_misto=(r.mista>r.diretta).sum(),rischio_etf=(r.diretta>r.media_etf).sum()))
    save(rec,'verdetti')
if __name__=='__main__':
    save(sum((diagnostics(m) for m in ['TR','USA','EU']),[]),'sensibilita')
    stability()
