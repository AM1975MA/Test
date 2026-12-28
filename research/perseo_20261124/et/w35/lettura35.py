from insieme35 import *
def load(g,m):
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        u={k:ar[k] for k in ['v0','f0','r0','bounds0','stat','mo','dates','pesi','stop','choice','last','ids']}
        for j in range(1,7):u['v'+str(j)]=ar['v'+str(j)][ar['r'+str(j)]]
    return u
def metriche(v,d):
    z=metric(v,d)
    rr=v[:,1:]/v[:,:-1]-1;dd=100*(v/np.maximum.accumulate(v,1)-1.)
    t=np.arange(v.shape[1]);age=t-np.maximum.accumulate(np.where(dd==0,t,0),1)
    z.update(saldo=v[:,-1],Sharpe=rr.mean(1)/rr.std(1,ddof=1)*np.sqrt(252),vol=rr.std(1,ddof=1)*np.sqrt(252)*100,
      coda5=np.sort(rr,1)[:,:int(np.ceil(rr.shape[1]*.05))].mean(1)*100,
      durata=age.max(1),ulcer=np.sqrt(np.mean(dd**2,1)))
    a=z['CAGR'];b=z['maxDD']
    z['frontiera']=~(((a[:,None]>=a)&(b[:,None]>=b)&((a[:,None]>a)|(b[:,None]>b))).any(0))
    return z
def ordini(u,j,i):
    a=u['bounds'+str(j)];r=u['r'+str(j)][i]
    return u['f'+str(j)][a[r]:a[r+1]]
def terminal(m):
    results=[];anni=[];curve=[];effetti=[];episodi=[];wait=[];sel=[];roll=[];ris=[];var=[]
    for g in gruppi:
        u=load(g,m)
        d=pd.DatetimeIndex(u['dates']);mo=u['mo'];end=mo[-1]
        stats=u['stat'];w=u['pesi'];st=u['stop'];v=u['v0']
        def describe(v,days,tag,sc,stat=None):
            data=metriche(v,days)
            for i,k in enumerate(nomi):
                vals={f:x[i] for f,x in data.items()}
                for key in ['CAGR','maxDD','Calmar','Sortino','Sharpe','durata','ulcer','coda5']:
                    vals['d'+key]=data[key][i]-data[key][0]
                    if key in ['CAGR','maxDD','Calmar','Sortino']:vals['t_'+key]=data[key][i]-data[key][1]
                if stat is not None:
                    vals.update(dict(zip(['ordini','stop','costi','nominale','acquisti_parziali','vendite_parziali','stop_parziali','rifiuti','in_coda','restano','contemporanee'],stat[i])))
                results.append(dict(area=m,gruppo=g,periodo=tag,scenario=sc,metodo=k,**vals))
        for j,sc in enumerate(scene):
            ss=(mo[24] if j==5 else mo[48] if j==6 else 0)
            vv=u[f'v{j}'];assert vv.shape[1]==len(d)-ss
            describe(vv,d[ss:],sc if j>=5 else 'intero',sc if j<5 else 'positivo',stats[:,j])
        for tag,i,j in [('2020-23',0,48),('2024-26',48,82),('senza26',0,72),('2020-21',0,24),('2022-23',24,48)]:
            sl=slice(mo[i],mo[j]+1);describe(v[:,sl],d[sl],tag,'positivo')
        for year in range(7):
            a=mo[12*year];b=mo[min(12*year+12,82)];val=metric(v[:,a:b+1],d[a:b+1])
            for i,k in enumerate(nomi):anni.append([m,g,k,year+2020,100*(v[i,b]/v[i,a]-1),val['maxDD'][i],val['Sortino'][i]])
        window=[]
        for a,b in zip(mo,mo[36:]):
            cm=metric(v[:,a:b+1],d[a:b+1]);xx=np.stack([cm[key] for key in ['CAGR','maxDD','Calmar','Sortino']],1)
            window.append(xx-xx[0])
            if g=='FULL':
                for i,k in enumerate(nomi):var.append([m,k,d[a].date(),d[b].date(),*window[-1][i]])
        for i,k in enumerate(nomi):
            dif=np.array(window)[:,i]
            roll.append([m,g,k,len(dif),*(dif>1.e-9).sum(0),((dif[:,2:]>1.e-9).all(1)).sum(),*np.median(dif,0)])
            j=1;dd1=v[i]/np.maximum.accumulate(v[i])-1
            r=np.diff(np.log(v[j]));s=np.diff(np.log(v[i]));diff=100*(s-r)
            gain=diff[r<0].sum();cost=-diff[r>0].sum();flat=diff[r==0].sum()
            assert abs(gain-cost+flat-100*np.log(v[i,-1]/v[j,-1]))<1.e-8
            f=ordini(u,0,i)
            hold=np.bincount(f['day'],weights=f['qty'],minlength=end).cumsum()
            qty=w[i].sum(1);flag=(np.abs(w[i]-w[j])>1.e-10).any(1)|((np.abs(st[i]-st[j])>1.e-10)&(w[i]>0)).any(1)
            flag|=((u['ids'][i]!=u['ids'][j])&(w[i]>0)).any(1);interv=np.flatnonzero(flag&~np.r_[False,flag[:-1]])
            cambi=np.flatnonzero(np.abs(diff)>1.e-8)
            effetti.append([m,g,k,len(interv),flag.sum(),(hold<.5).sum(),qty.mean()*100,gain,cost,flat,diff.sum(),len(cambi),stats[i,0,2]-stats[j,0,2]])
            if g=='FULL':
                lo=dd1.argmin();hi=v[i,:lo+1].argmax();rg=np.flatnonzero(v[i,lo:]>=v[i,hi])
                episodi.append([m,k,d[hi].date(),d[lo].date(),d[lo+rg[0]].date() if len(rg) else '',100*dd1[lo],lo-hi,int(rg[0]) if len(rg) else np.nan])
                for a in mo:curve.append([m,k,d[a].date(),v[i,a],dd1[a]*100])
        for s,name in enumerate(selezione):
            sel.append([m,g,name,*[(u['choice'][:,s]==nomi.index(k)).sum() for k in rosa]])
            if g=='FULL':
                for j,i in enumerate(u['choice'][:,s]):
                    wait.append([m,name,d[mo[j]].date(),d[u['last'][j]].date() if u['last'][j]>=0 else '',nomi[i]])
    return results,anni,curve,effetti,episodi,sel,roll,wait,var
def aggregate(x):
    keys=['area','periodo','scenario','metodo']
    both=(x.dCalmar>1.e-9)&(x.dSortino>1.e-9)
    y=x.assign(cresce=x.dCAGR>1e-8,protegge=x.dmaxDD>1e-8,calmar=x.dCalmar>1.e-9,sortino=x.dSortino>1.e-9,entrambi=both,pareto=(x.dCAGR>1.e-8)&(x.dmaxDD>1.e-8))
    a=y.groupby(keys,sort=False)
    assert a.size().eq(30).all()
    med=a[['CAGR','maxDD','Calmar','Sortino','dCAGR','dmaxDD','dCalmar','dSortino','t_Calmar','t_Sortino','durata','ulcer','coda5','dSharpe','dulcer']].median()
    return pd.concat([med,a[['cresce','protegge','calmar','sortino','entrambi','pareto']].sum(),
                    a[['dCalmar','dSortino']].quantile(.10).rename(columns={'dCalmar':'p10','dSortino':'s10'})],axis=1).reset_index()
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(terminal,aree)))
    ds=pd.DataFrame(sum(tabs[0],[]));save('cataloghi',ds.query("gruppo=='FULL'"));save('panieri',aggregate(ds.query("gruppo!='FULL'")))
    ds.to_csv(q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    for parts,n,key in zip(tabs[1:],['anni','percorsi','effetti','episodi','scelte','mobili','decisioni','finestre'],[
        'area gruppo metodo anno rendimento maxDD Sortino','area metodo data valore calo',
        'area gruppo metodo episodi sedute senza_posizioni obiettivo beneficio_cali costo_rialzi piatti totale giorni_diversi delta_costi',
        'area metodo picco minimo recupero maxDD discesa risalita','area gruppo metodo '+' '.join(rosa),
        'area gruppo metodo finestre crescita calo calmar sortino entrambi medCAGR medDD medCalmar medSortino',
        'area metodo mese fine_interno regola','area metodo inizio fine dCAGR dmaxDD dCalmar dSortino']):
        a=pd.DataFrame(sum(parts,[]),columns=key.split())
        if n=='anni':
            for m in aree:save('anni_'+m,a.query('area==@m'))
        else:save(n,a)
    print(ds.shape)
