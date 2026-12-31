"""Esiti delle scelte locali, senza confonderne la somma con l'effetto sul conto."""
from simula import *
def main():
    outcomes=[];loss=[];decs=[];local=[];ladder=[];audit=[]
    for m in AREAS:
        e=area(m)
        for g in G:
            a,p,act,obj=readplan(e,g);h=a['h'];z=load(D6/f'{m}_{g}_conto.npz')
            y=a['eff'][:,:,:,0].mean(2);size=a['size'];level=obj['Z'][h,1]
            for j,name in enumerate(['U','R']):
                key=dict(area=m,gruppo=g,azione=name)
                valid=np.isfinite(y[:,j]);trained=np.isfinite(p['D'][:,j]);sel=trained&valid
                audit.append(dict(**key,occasioni=len(h),disponibili=(size[:,j]>0).sum(),maturi=valid.sum(),stimati=trained.sum(),valutabili=sel.sum()))
                for tag in ('M','V','J','D'):
                    x=sel&np.isfinite(p[tag][:,j]);dif=p[tag][x,j]-y[x,j];ss=np.sum(dif*dif);sm=np.sum((p['M'][x,j]-y[x,j])**2)
                    loss.append(dict(**key,modello=tag,n=x.sum(),sse=ss,media_sse=sm,skill=(1-ss/sm)*100 if sm else np.nan,
                        previsto=p[tag][x,j].mean() if x.any() else np.nan,realizzato=y[x,j].mean() if x.any() else np.nan,
                        positivo=(p[tag][x,j]>10).sum()))
                for b in [0,.25,.5,.75]:
                    ix=valid&(level==b)
                    if ix.any():
                        f=a['eff'][ix,j].mean(1);v=y[ix,j]
                        ladder.append(dict(**key,livello=int(100*b),n=len(v),stimati=trained[ix].sum(),media_pb=v.mean(),mediana_pb=np.median(v),positivi=(v>0).sum(),ordini=f[:,2].mean(),costi_pb=f[:,3].mean()))
            idx=np.arange(len(h))
            for tag,c in act.items():
                target=(c<0).astype(int);ok=c!=0
                pred=p['D' if tag in ('U','R','D0') else tag][idx,target];x=y[idx,target];v=ok&np.isfinite(x)
                for typ,cond in [('tutte',np.ones_like(v)),('aumento',(a['age']==0)&(a['last']>0)),('riduzione',(a['age']==0)&(a['last']<0)),('stabile',a['age']>0)]:
                    k=ok&cond;vv=v&cond
                    decs.append(dict(area=m,gruppo=g,modello=tag,fase=typ,date=cond.sum(),uscite=(c[k]>0).sum(),rientri=(c[k]<0).sum(),
                        mature=vv.sum(),positive=(x[vv]>0).sum(),somma_prevista=pred[vv].sum(),somma_reale=x[vv].sum()))
                for sc in S:
                    effect=10000*np.log(z[sc+tag][-1]/z[sc+'I150'][-1])
                    lag=int(sc[-1])-1;obs=a['eff'][idx,target,lag,0]
                    local.append(dict(area=m,gruppo=g,scenario=sc,modello=tag,interventi=ok.sum(),maturi=v.sum(),locali_pb=obs[v].sum() if sc.startswith('c') else np.nan,
                                  conto_pb=effect,divario=effect-obs[v].sum() if sc.startswith('c') else np.nan))
        print(m,flush=True)
    for k,j in zip([audit,loss,ladder,decs,local],['numeri','errori','gradini','scelte','locale']):
        x=put(k,j+'_tutti',True);put(x[x.gruppo=='FULL'],j)
        f=x[x.gruppo!='FULL']
        if j=='errori':
            c=f.groupby(['area','azione','modello'],as_index=False).agg(n=('n','sum'),sse=('sse','sum'),base=('media_sse','sum'),migliori=('skill',lambda x:(x>0).sum()))
            c['skill']=100*(1-c.sse/c.base);put(c,'errori_meta')
        if j=='gradini':
            c=f.groupby(['area','azione','livello'],as_index=False).agg(meta=('n','size'),n=('n','sum'),favorevoli=('media_pb',lambda x:(x>0).sum()),mediana_pb=('media_pb','median'))
            put(c,'gradini_meta')
if __name__=='__main__':main()
