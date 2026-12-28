"""Qualità delle probabilità, decisioni simultanee, controfattuali e alternative scartate."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
q=p/'privato'
def save(k,v):v.to_csv(p/(k+'.csv'),index=False,float_format='%.11g')
def priv(k,v):v.to_csv(q/(k+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
def sintesi(k,df,keys):
    priv(k,df)
    u=df[df.gruppo=='FULL']
    v=df[df.gruppo!='FULL'].groupby(['area',*keys]).median(numeric_only=True).reset_index()
    v['gruppo']='mediana30'
    save(k,pd.concat([u,v]))
def mean(x):return x.mean() if len(x) else np.nan
def perday(x,dates):
    n=np.bincount(dates)
    return ((x/n[dates,None]).sum(0)/(n>0).sum())
brier=[];cash=[];pay=[];layer=[];signals=[];changes=[];errors=[]
for path in sorted(q.glob('X_*.npz')):
    _,g,m=path.stem.split('_')
    with np.load(path) as a,np.load(q/f'prev_{g}_{m}.npz') as pr,np.load(q/f'valori_{g}_{m}.npz') as lab:
        ix=a['ix'];r=pr['prob'];X=a['X'];true=a['Y'];sel=pr['prev'][8,1];aux=lab['aux'][8];y=lab['y'][8]
        assert np.array_equal(ix,pr['ix']) and np.array_equal(ix,lab['ix'])
        valid=np.isfinite(r[:,:,0,0])&np.isfinite(true[:,:,0])
        assert (r[valid]>=0).all() and (r[valid]<=1).all()
        ii,jj=np.where(valid);x=X[valid];ret=a['ritorni'][valid]
        scores=(r[valid]-true[valid][:,None,:])**2
        for h,name in enumerate(['sotto_mediana','sotto_alternativa','negativo']):
            val=perday(scores[:,:,h],ii)
            brier.append([m,g,name,len(ii),len(np.unique(ii)),*val])
            for j,L in enumerate('ABTG'):
                layer.append([m,g,name,L,val[0]-val[6+j],val[2+j]-val[1]])
        for label,validity in [('tutte',np.ones(len(ii),bool)),('forte_ingresso',x[:,4]>=.70),('calo_20',x[:,7]<=-.20),('gruppo_assente',x[:,18]==1),
            ('discorde',(x[:,18]==0)&((x[:,11]>0)!=(x[:,15]>0))),('entrambi_giu',(x[:,18]==0)&(x[:,11]<=0)&(x[:,15]<=0)),
            ('titolo_giu_gruppo_su',(x[:,18]==0)&(x[:,11]<=0)&(x[:,15]>0)),('titolo_su_gruppo_giu',(x[:,18]==0)&(x[:,11]>0)&(x[:,15]<=0))]:
            s=ret[validity]
            signals.append([m,g,label,len(s),mean(s[:,0])*100,mean(s[:,0]<0)*100,mean(s[:,0]<=s[:,1])*100,mean(s[:,0]<s[:,2])*100])
        # Regola primaria, applicata senza alcuna condizione sugli esiti disponibili
        vals=np.where(np.isfinite(sel[:,:,:2]),sel[:,:,:2],-np.inf).reshape(len(ix),4)
        opt=vals.argmax(1);go=vals.max(1)>5
        col=opt//2;kind=opt%2;key=np.arange(len(ix))
        seen=np.isfinite(y[key,col,kind]);mature=go&seen
        missed=(~go)&np.isfinite(vals.max(1))&seen
        benefit=y[key,col,kind]
        part=np.isfinite(sel[:,:,0])&np.isfinite(y[:,:,0])
        for h,tag in enumerate(['uscita','cambio','meta']):
            v=y[:,:,h];other=aux[part]
            z=part&(sel[:,:,h]>5)
            d=v[part];est=sel[:,:,h][part]
            errors.append([m,g,tag,len(d),mean(est),mean(d),mean(d>0)*100,np.sqrt(mean((est-d)**2)),np.sqrt(mean(d**2)),z.sum(),mean(v[z])])
        for label,msk in [('azioni',mature),('uscita',mature&(kind==0)),('cambio',mature&(kind==1)),('mantieni',missed)]:
            ids=np.flatnonzero(msk);cols=col[ids];c=kind[ids]
            net=benefit[ids];opp=y[ids,cols,1-c]
            fee=aux[ids,cols,0];orders=aux[ids,cols,1];buy=aux[ids,cols,2]
            pay.append([m,g,label,len(ids),mean(vals[ids].max(1)),mean(net),sum(net>1.e-9),sum(net< -1.e-9),sum(abs(net)<=1.e-9),
                mean(opp),mean(y[ids,cols,2]),mean(fee),mean(orders),mean(buy)*100,mean((net>opp)&(net>0))*100])
        cash.append([m,g,np.isfinite(vals.max(1)).sum(),go.sum(),sum(go&(kind==0)),sum(go&(kind==1)),mature.sum(),sum(benefit[mature]>1.e-9),sum(benefit[mature]< -1.e-9),sum(missed)])
        for i in np.flatnonzero(go):changes.append([m,g,ix[i],col[i],int(kind[i]),vals[i].max(),benefit[i],y[i,col[i],1-kind[i]],aux[i,col[i],0]])
cols='area gruppo bersaglio casi date minima completa no_A no_B no_T no_G solo_A solo_B solo_T solo_G'.split()
sintesi('brier',pd.DataFrame(brier,columns=cols),['bersaglio'])
df=pd.DataFrame(layer,columns='area gruppo bersaglio layer guadagno_solo guadagno_condizionato'.split())
sintesi('layer',df,['bersaglio','layer'])
gain=df[df.gruppo!='FULL'].groupby(['area','bersaglio','layer'])[['guadagno_solo','guadagno_condizionato']].agg(lambda v:sum(v>1.e-12)).reset_index()
save('miglioramenti',gain)
sintesi('stati',pd.DataFrame(signals,columns='area gruppo stato casi rendimento negativo sotto_mediana sotto_alternativa'.split()),['stato'])
sintesi('decisioni',pd.DataFrame(pay,columns='area gruppo tipo casi previsto_pb netto_pb positivi negativi invariati altra_azione_pb meta_pb commissioni_cambio_pb ordini_cambio acquisto_cambio_pct migliore_pct'.split()),['tipo'])
sintesi('errore',pd.DataFrame(errors,columns='area gruppo obiettivo casi stima_pb reale_pb favorevoli_pct rmse rmse_zero sopra5 netto_sopra5'.split()),['obiettivo'])
save('attivazioni',pd.DataFrame(cash,columns='area gruppo valutate segnali uscite cambi maturi positivi negativi mantenute_mature'.split()))
priv('interventi',pd.DataFrame(changes,columns='area gruppo t slot cambio previsto_pb esito_pb alternativo_pb costo_cambio_pb'.split()))
