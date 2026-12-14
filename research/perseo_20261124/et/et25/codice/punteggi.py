"""Aggregazione con eguale peso ai mesi. Le bande usano il motore congelato di ET24."""
from modelli import *
from valuta import conf
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
T=len(MONTHS)
MET=['Brier','MSE','Modulo','Corretti']
def score(a,ix,fo,y,n,sel):
    j,mo=a['j'][ix],a['mo'][ix]
    z=np.flatnonzero(np.isfinite(y)&np.isfinite(fo[:,0,0])&sel)
    idx=(j[z]*T+mo[z]).astype(int)
    num=np.bincount(idx,minlength=n*T)
    active=np.where(num>0,num,np.nan)
    f=np.empty((n*T,len(MOD),4))
    actual=y[z];tg=targets(actual)
    for k in range(len(MOD)):
        for r in range(4):
            pred0=fo[z,k,r%3].astype(float) if k<len(MOD)-1 else (.5 if r%3==0 else 0.)
            if r==3:loss=((pred0>.5)==(actual>0)).astype(float)
            else:loss=(pred0-tg[:,r])**2
            f[:,k,r]=np.bincount(idx,loss,minlength=n*T)/active
    return num.reshape(n,T),f.reshape(n,T,len(MOD),4)
def lines(m,names,num,sc,mode,h):
    res=pd.DataFrame({'market':m,'ticker':names,'modo':mode,'h':h,'n':num.sum(1),'mesi':(num>0).sum(1),
                      'inizio':(num[:,:24]>0).sum(1),'fine':(num[:,24:]>0).sum(1)})
    rows={}
    med=np.nanmean(sc,axis=1)
    for k,model in enumerate(MOD):
        for r in range(4):rows[model+'_'+MET[r]]=med[:,k,r]
    delta=None
    if mode=='singolo' and h==21:
        delta=np.stack([sc[:,:,MOD.index(b),:2]-sc[:,:,MOD.index(c),:2] for c,b in PAIRS[:7]],axis=2)
        for tag,v in [('tot',np.nanmean(delta,axis=1)),('prima',np.nanmean(delta[:,:24],axis=1)),('dopo',np.nanmean(delta[:,24:],axis=1)),
                 ('senza', (np.nansum(delta,axis=1)-np.max(np.where(np.isfinite(delta),delta,-np.inf),axis=1))/np.maximum(1,res.mesi.to_numpy()[:,None,None]-1))]:
            for k,co in enumerate(PAIRS[:7]):
                for r in range(2):rows[co+'_'+MET[r]+'_'+tag]=np.where((res.mesi>1) if tag=='senza' else (res.mesi>0),v[:,k,r],np.nan)
    return pd.concat([res,pd.DataFrame(rows)],axis=1),delta
def main():
    records=[];monthly=[];single=[];single_d=[];other=[];macro=[];forecasts=[]
    for m in MK:
        a=carica(m);a.pop('x');d,names,cl,op=dati(m)
        ix=np.load(OUT/f'{m}_indici.npy')
        mo=a['mo'][ix];i=a['i'][ix];j=a['j'][ix]
        for h in [21,'M',1,5,10]:
            print(m,h,flush=True)
            y=a['r'+str(h)][ix]
            for mode in ['singolo','comune']+(['consecutive'] if h==21 else []):
                fo=pred(m,21 if h=='M' else h,'comune' if mode=='comune' else 'singolo')
                mask=a['clean'][ix] if mode=='consecutive' else np.ones(len(ix),bool)
                num,sc=score(a,ix,fo,y,len(names),mask)
                sm=np.nanmean(sc,axis=0);med=np.nanmean(sm,axis=0)
                if mode!='consecutive':
                    df,delta=lines(m,names,num,sc,mode,h)
                    if mode=='singolo' and h==21:
                        single.append(df);single_d.append(delta)
                    else:other.append(df)
                if mode=='singolo' and h==21:
                    take=np.flatnonzero(calendario(d)[1][i]>=0)
                    with np.load(DEST/f'{m}_21.npz') as raw:
                        table=pd.DataFrame(dict(market=m,ticker=names[j[take]],date=d[i[take]],cut=d[i[take]-1],train=raw['train'][take],
                          ago=a['prev'][ix[take]],now=a['state'][ix[take]],clean=a['clean'][ix[take]],r21=y[take],rM=a['rM'][ix[take]]))
                    for k,mod in enumerate(MOD[:-1]):
                        for r,target in enumerate(['p','r','abs']):table[mod+'_'+target]=fo[take,k,r]
                    forecasts.append(table)
                for k,model in enumerate(MOD):
                    for u,mm in enumerate(MONTHS):
                        monthly.append([m,mode,h,model,str(mm),int(num[:,u].sum()),int((num[:,u]>0).sum()),*sm[u,k]])
                emitted=np.isfinite(fo[:,0,0])&mask
                if h=='M':emitted&=calendario(d)[1][i]>=0
                for co in PAIRS:
                    x,b=map(MOD.index,co)
                    dd=sm[:,b]-sm[:,x]
                    for r,t in enumerate(MET[:3]):
                        diff=dd[:,r];a1=med[b,r];a2=med[x,r]
                        if mode=='singolo' and h==21 and r<2 and co in PAIRS[:7]:macro.append(diff)
                        records.append([m,mode,h,t,co,int(num.sum()),int((num.sum(1)>0).sum()),int((num.sum(0)>0).sum()),
                            a1,a2,med[0,r],med[-1,r],a1-a2,100*(1-a2/a1),np.nanmean(diff[:24]),np.nanmean(diff[24:]),
                            (np.nansum(diff)-np.nanmax(diff))/(np.isfinite(diff).sum()-1),med[x,3],med[b,3],int(emitted.sum())])
                del fo,sc
        del a
    scores=pd.DataFrame(records,columns='market modo h metrica contrasto n strumenti mesi base esteso H Z delta gain_pct prima dopo senza acc_esteso acc_base emesse'.split())
    salva(scores,'sintesi.csv')
    tm=pd.DataFrame(monthly,columns=['market','modo','h','modello','mese','n','strumenti']+MET)
    salva(tm,'mensili.csv.gz')
    annual=tm.query("modo=='singolo' and h==21").copy()
    annual['anno']=annual.mese.str[:4]
    ann=annual.groupby(['market','anno','modello'])[MET].mean().unstack()
    out=pd.DataFrame(index=ann.index)
    for metric in MET[:3]:
        for co in PAIRS:
            out[co+'_'+metric]=100*(1-ann[metric,co[0]]/ann[metric,co[1]])
    salva(out.reset_index(),'annuali.csv')
    fm=pd.concat(forecasts,ignore_index=True)
    (RES/'previsioni').mkdir(exist_ok=True)
    for key,sub in fm.groupby(fm.date.dt.year.astype(str)+'S'+(1+(fm.date.dt.month-1)//6).astype(str)):
        salva(sub,'previsioni/'+key+'.csv.gz')
    salva(pd.concat(other,ignore_index=True),'dettaglio.csv.gz')
    xx=np.stack(macro)
    met=scores.query("modo=='singolo' and h==21 and metrica!='Modulo' and contrasto!='LB' and contrasto!='UL'").copy().reset_index(drop=True)
    assert len(met)==len(xx)==42
    for bl in [6,3,12]:
        obs,se,c=conf(xx,bl)
        np.testing.assert_allclose(obs,met.delta,rtol=1.e-7,atol=1e-14)
        met['se'+str(bl)]=se;met['cut'+str(bl)]=c
        met['lo'+str(bl)]=obs-se*c;met['hi'+str(bl)]=obs+se*c
    salva(met,'bande.csv')
    tt=pd.concat(single,ignore_index=True);keep=tt.mesi>=36
    v=np.concatenate(single_d)[keep].transpose(0,2,3,1).reshape(-1,T)
    print('famiglia congiunta',v.shape,flush=True)
    obs,se,c=conf(v,6)
    delta=obs.reshape(-1,7,2);se=se.reshape(-1,7,2)
    extra={}
    for k,co in enumerate(PAIRS[:7]):
        for r,t in enumerate(MET[:2]):
            stem=co+'_'+t+'_'
            np.testing.assert_allclose(delta[:,k,r],tt.loc[keep,stem+'tot'],rtol=1.e-8,atol=1.e-15)
            for tag,sgn in [('lo',-1),('hi',1)]:
                field=np.full(len(tt),np.nan);field[keep]=delta[:,k,r]+sgn*c*se[:,k,r]
                extra[stem+tag]=field
            if co[1]=='L':
                ok=keep&(tt.inizio>=12)&(tt.fine>=12)&(extra[stem+'lo']>0)&(tt[stem+'prima']>0)&(tt[stem+'dopo']>0)&(tt[stem+'senza']>0)
                for other0 in ('BTHZ' if r else 'BTH'):
                    ok&=tt[co[0]+'_'+t]<tt[other0+'_'+t]
                extra[stem+'candidato']=ok
    tt=pd.concat([tt,pd.DataFrame(extra)],axis=1);tt['cut']=c
    salva(tt,'strumenti21.csv.gz')
    print('cut',c,'idonei',sum(keep),'candidati',tt.filter(like='candidato').sum().sum())
if __name__=='__main__':main()
