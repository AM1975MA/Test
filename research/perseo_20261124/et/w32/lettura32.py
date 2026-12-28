from regole32 import *
from supplemento import aggiunte,ulteriori
nomi=nomi+aggiunte
base={**base,**ulteriori}
metodi=nomi
class Unite(dict):
    def close(self):pass
def unione(g,m):
    with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as b:
        u=Unite({k:a[k] for k in ['mo','dates','veto','scambio','allarme']})
        for k in ['v'+str(j) for j in range(7)]+['f0','stat','pesi','cap','freno']:u[k]=np.concatenate([a[k],b[k]])
        u['r0']=np.r_[a['r0'],b['r0']+len(a['bounds0'])-1]
        u['bounds0']=np.r_[a['bounds0'],b['bounds0'][1:]+len(a['f0'])]
        for k in ['SCARTO','DEBOLE']:u[k]=b[k]
    return u
confronti=[(k,'BP') for k in nomi if k!='BP']+[(k,'TEMPI') for k in nomi if k not in ['BP','TEMPI']]+[(k,v) for k,v in base.items() if v not in ('BP','TEMPI')]+[('ROTAZIONE','CASSA_ALT')]+[(k,'E0') for k in ritorni]
confronti+=[('R_DEBOLE','C_DEBOLE'),('R_SCARTO','C_SCARTO'),('ST_MODELLO','MODELLO'),('ST_MERCATO','MERCATO'),('ME_SINGOLA','MERCATO')]
assert len(confronti)==len(set(confronti))
def save(name,x):x.to_csv(p/(name+'.csv'),index=False,float_format='%.10g')
def metrics(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[:,1:]/v[:,:-1]-1;dd=100*(v/np.maximum.accumulate(v,1)-1.)
    t=np.arange(v.shape[1]);age=t-np.maximum.accumulate(np.where(dd==0,t,0),1)
    return dict(CAGR=100*((v[:,-1]/v[:,0])**(1/y)-1),maxDD=dd.min(1),saldo=v[:,-1],
        Sharpe=rr.mean(1)/rr.std(1,ddof=1)*np.sqrt(252),vol=rr.std(1,ddof=1)*np.sqrt(252)*100,
        Sortino=rr.mean(1)/np.sqrt((np.minimum(0.,rr)**2).mean(1))*np.sqrt(252),
        coda5=np.sort(rr,1)[:,:int(np.ceil(rr.shape[1]*.05))].mean(1)*100,
        durata=age.max(1),ulcer=np.sqrt(np.mean(dd**2,1)))
def ordini(u,j,i):
    a=u['bounds'+str(j)];r=u['r'+str(j)][i]
    return u['f'+str(j)][a[r]:a[r+1]]
def terminal(m):
    results=[];anni=[];curve=[];effetti=[];episodi=[];alt=[];forecast=[];wait=[];stati=[]
    _,ap=loadmarket(m)
    for g in gruppi:
        u=unione(g,m);dd=np.load(q/f'pred_{g}_{m}.npz')
        z=np.load(q/f'seg_{g}_{m}.npz');d=pd.DatetimeIndex(u['dates']);mo=u['mo'];end=mo[-1]
        stats=u['stat'];fr=u['freno'];w=u['pesi'];cap=u['cap']
        v=u['v0'];bindex=[nomi.index(base[k]) for k in nomi]
        def describe(v,days,tag,sc,stat=None):
            data=metrics(v,days)
            for i,k in enumerate(nomi):
                vals={f:x[i] for f,x in data.items()}
                for key in ['CAGR','maxDD']:
                    for prefix,j in [('d',0),('t_',1),('effetto_',bindex[i])]:
                        vals[prefix+key]=data[key][i]-data[key][j]
                if stat is not None:
                    vals.update(dict(zip(['ordini','stop','costi','nominale','acquisti_parziali','vendite_parziali','stop_parziali','rifiuti','in_coda','restano','contemporanee'],stat[i])))
                results.append(dict(area=m,gruppo=g,periodo=tag,scenario=sc,metodo=k,base=base[k],**vals))
        for j,sc in enumerate(scene):
            ss=(mo[24] if j==5 else mo[48] if j==6 else 0)
            vv=u[f'v{j}'];assert vv.shape[1]==len(d)-ss
            describe(vv,d[ss:],sc if j>=5 else 'intero',sc if j<5 else 'vigilia',stats[:,j])
        for tag,i,j in [('2020-23',0,48),('2024-26',48,82),('senza26',0,72),('2020-21',0,24),('2022-23',24,48)]:
            sl=slice(mo[i],mo[j]+1);describe(v[:,sl],d[sl],tag,'vigilia')
        for year in range(7):
            a=mo[12*year];b=mo[min(12*year+12,82)];val=metrics(v[:,a:b+1],d[a:b+1])
            for i,k in enumerate(nomi):anni.append([m,g,k,year+2020,100*(v[i,b]/v[i,a]-1),val['maxDD'][i]])
        # Ritiri di rischio, rialzi persi ed esiti sulle medesime date del MaxDD di BP.
        bpdd=v[0]/np.maximum.accumulate(v[0])-1
        low=bpdd.argmin();high=v[0,:low+1].argmax()
        ff=u['f0'];ref=u['r0'];bounds=u['bounds0']
        for i,k in enumerate(nomi):
            j=bindex[i];dd1=v[i]/np.maximum.accumulate(v[i])-1
            r=np.diff(np.log(v[j]));s=np.diff(np.log(v[i]));diff=100*(s-r)
            gain=diff[r<0].sum();cost=-diff[r>0].sum();flat=diff[r==0].sum()
            assert abs(gain-cost+flat-100*np.log(v[i,-1]/v[j,-1]))<1.e-8
            f=ff[bounds[ref[i]]:bounds[ref[i]+1]]
            hold=np.bincount(f['day'],weights=f['qty'],minlength=end).cumsum()
            qty=w[i].sum(1)*np.minimum(cap[i],fr[i,0])
            og=w[j].sum(1)*np.minimum(cap[j],fr[j,0])
            flag=qty<og-1e-10
            if k in dinamici:flag=fr[i,0]<1
            interv=np.flatnonzero(flag&~np.r_[False,flag[:-1]])
            cambi=np.flatnonzero(np.abs(diff)>1.e-8)
            effetti.append([m,g,k,base[k],len(interv),flag.sum(),(hold<.5).sum(),qty.mean()*100,gain,cost,flat,diff.sum(),100*(v[i,low]/v[i,high]-1),len(cambi),stats[i,0,2]-stats[j,0,2]])
            if g=='FULL':
                lo=dd1.argmin();hi=v[i,:lo+1].argmax();rg=np.flatnonzero(v[i,lo:]>=v[i,hi])
                episodi.append([m,k,d[hi].date(),d[lo].date(),d[lo+rg[0]].date() if len(rg) else '',100*dd1[lo],lo-hi,int(rg[0]) if len(rg) else np.nan])
                if k in ['BP','TEMPI','FRENO','FRENO_BP','ANTICIPO','SEMI','BUDGET','VOL','RISCHIO','FRENO_RISCHIO','PROFONDITA','VELOCE','STOP_STRETTO','STOP_LARGO','QUOTA','MERCATO','ME_SINGOLA','ST_MERCATO','MODELLO','SINGOLA','E0','BP_MERCATO','ST_MODELLO']:
                    for a in mo:curve.append([m,k,d[a].date(),v[i,a],dd1[a]*100])
        # Valutazione delle strategie di rientro sulle stesse finestre, non su picchi ricercati a posteriori.
        mask=u['allarme'];starts=np.flatnonzero(mask&~np.r_[False,mask[:-1]]);ends=np.flatnonzero(mask&~np.r_[mask[1:],False])+1
        for k in ['E0','E25','E50','E75','TEMPI','MERCATO',*ritorni]:
            i=nomi.index(k);j=nomi.index('TEMPI')
            forgone=[];avoided=[];span=[];days=(w[i].sum(1)<1.e-10)&mask
            for a,b in zip(starts,ends):
                span.append(days[a:b].sum());t=min(b+1,end)
                rr=100*(v[j,t]/v[j,a]-1);sr=100*(v[i,t]/v[i,a]-1)
                if rr>0:forgone.append(rr-sr)
                else:avoided.append(sr-rr)
            wait.append([m,g,k,len(span),mask.sum(),days.sum(),sum(days[1:]&~days[:-1]),max(span,default=0),len(forgone),np.mean(forgone),len(avoided),np.mean(avoided)])
        # Le etichette delle previsioni entrano esclusivamente in questa diagnosi.
        ix=dd['ix'];t=ix;ids=z['BP_ids'][ix];aw=z['BP_w'][ix];pr=dd['attese'];av=dd['media'];wk=dd['week'][ix];n=ap.shape[1]
        for j,h in enumerate(H):
            ok=(t+h<=end)&wk
            r,c=np.nonzero(ok[:,None]&(aw>0)&np.isfinite(pr[:,:,j]));l=ids[r,c]
            y=np.log(ap[t[r]+h,l]/ap[t[r],l])
            f=pr[r,c,j];null=av[r,c,j]
            # Non duplicare un segnale quando si attivano entrambe le posizioni.
            daily=t[(u['veto'][t,j])&(t+h<=end)]
            rv=100*(v[1,daily+h]/v[1,daily]-1)
            forecast.append([m,g,h,len(np.flatnonzero(np.isfinite(dd['quota'][:,j])&wk)),np.median(dd['valid'][wk]),100*np.nanmedian(dd['quota'][wk,j]),np.isfinite(y).sum(),
                100*np.sqrt(np.nanmean((y-f)**2)),100*np.sqrt(np.nanmean((y-null)**2)),np.mean(np.sign(y[np.isfinite(y)])==np.sign(f[np.isfinite(y)]))*100,
                len(rv),np.sum(rv>0),np.mean(rv),np.median(rv),np.mean(u['veto'][:,j])*100])
        ualt=u['scambio'][t];slot=dd['debole']
        for tag,flag in [('candidata',dd['prove']),('sostituzione',ualt),('R_DEBOLE',u['DEBOLE'][t]),('R_SCARTO',u['SCARTO'][t])]:
            a=np.flatnonzero(flag&(t+5<=end));h=t[a];oldid=ids[a,slot[a]];newid=dd['candidato'][a]
            ro=ap[h+5,oldid]/ap[h,oldid]-1;rn=ap[h+5,newid]/ap[h,newid]-1
            valid=np.isfinite(ro)&np.isfinite(rn);success=valid&(rn>.0035)&(rn>ro+.0035)
            alt.append([m,g,tag,len(a),valid.sum(),success.sum(),np.mean(dd['prob'][a])*100,np.mean(success[valid])*100,np.mean(rn[valid]-ro[valid])*100,np.mean(rn[valid])*100,u[{'R_SCARTO':'SCARTO','R_DEBOLE':'DEBOLE'}.get(tag,'scambio')].sum()])
        for name,h in [('rischio',10),('ripresa',2)]:
            a=np.flatnonzero(dd['week']);ok=(a+h<=end)&np.isfinite(dd[name]);a=a[ok]
            real=((v[0,a+2]>v[0,a]) if h==2 else (np.min(v[0,a[:,None]+np.arange(1,11)],axis=1)<=v[0,a]*.96)).astype(float)
            pred=dd[name][ok];naive=dd['ref_'+name][ok];fire=pred> .55 if h==2 else pred>=.30
            stati.append([m,g,name,len(a),np.mean(real)*100,fire.sum(),np.mean(real[fire])*100,np.mean(real[~fire])*100,np.mean((real-pred)**2),np.mean((real-naive)**2)])
        z.close();u.close();dd.close()
    return results,anni,curve,effetti,episodi,alt,forecast,wait,stati
def aggregate(x):
    keys=['area','periodo','scenario','metodo','base']
    both=(x.dCAGR>1e-8)&(x.dmaxDD>1e-8)
    y=x.assign(cresce=x.dCAGR>1e-8,protegge=x.dmaxDD>1e-8,entrambi=both,
      entrambiBase=(x.effetto_CAGR>1e-8)&(x.effetto_maxDD>1e-8),entrambiT=(x.t_CAGR>1e-8)&(x.t_maxDD>1e-8))
    a=y.groupby(keys,sort=False)
    assert a.size().eq(30).all()
    med=a[['CAGR','maxDD','dCAGR','dmaxDD','t_CAGR','t_maxDD','effetto_CAGR','effetto_maxDD','durata','ulcer','coda5']].median()
    return pd.concat([med,a[['cresce','protegge','entrambi','entrambiBase','entrambiT']].sum(),
                    a[['CAGR','maxDD']].quantile(.10).rename(columns={'CAGR':'p10','maxDD':'dd10'})],axis=1).reset_index()
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(terminal,aree)))
    ds=pd.DataFrame(sum(tabs[0],[]));save('cataloghi',ds.query("gruppo=='FULL'"));save('panieri',aggregate(ds.query("gruppo!='FULL'")))
    ds.to_csv(q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    for parts,n,key in zip(tabs[1:],['anni','percorsi','effetti','episodi','rotazione','qualita','attesa','probabilita'],[
        'area gruppo metodo anno rendimento maxDD','area metodo data valore calo',
        'area gruppo metodo base episodi sedute senza_posizioni obiettivo beneficio_cali costo_rialzi piatti totale su_calo_BP giorni_diversi delta_costi',
        'area metodo picco minimo recupero maxDD discesa risalita','area gruppo tipo previsioni valide successi probabilita realizzati scarto5 rendimento5 sedute_sostituzione',
        'area gruppo orizzonte settimane mediana_validi quota_posizioni casi rmse rmse_media segno veti rialzi media mediana sedute_veto_pct',
        'area gruppo metodo casi sedute stop_totale numero max_attesa rialzi costo_medio ribassi risparmio_medio',
        'area gruppo tipo casi frequenza segnali frequenza_si frequenza_no brier brier_media']):
        a=pd.DataFrame(sum(parts,[]),columns=key.split())
        if n=='anni':
            for m in aree:save('anni_'+m,a.query('area==@m'))
        else:save(n,a)
    print(ds.shape)
