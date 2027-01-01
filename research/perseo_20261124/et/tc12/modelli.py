"""TC12V,D,Z. Train only on labels matured on a prior date in every universe."""
from prevedi import *
from collections import defaultdict
more=['f_now','forza','vantaggio','cash','distanza','residuo','distanza2','residuo2']
tags=['Z','I150','V0','V','D0','D','Dmin','ZV','ZD','ZV0','Zgiorno','Zsenza']+['Z_'+k for k in entry]
def matrix(data,kind,full=True):
    names=inputs+(more if kind==1 and full else more[:3] if kind else [])
    xx=np.array([[a[k] for k in names] for a in data])
    area=np.array([[float(a['area']==m) for m in areas] for a in data]);pc=np.array([float(a['azione']=='PC') for a in data])[:,None]
    ns=[5,10,15] if kind else [5,10,21]
    dur=np.array([[float(a['passo' if kind else 'durata']==n) for n in ns] for a in data])
    return np.column_stack([xx,area,pc,dur,pc*xx,pc*area,pc*dur,*(dur[:,j,None]*xx for j in range(3))])
class Model:
    def __init__(self,t,kind,full=True):
        self.kind=kind;self.full=full
        data=t.to_dict('records');x=matrix(data,kind,full)
        self.mu=x.mean(0);self.sd=x.std(0).clip(min=1e-8)
        y=t[['attesa_netto','attesa_valore'] if kind else ['netto','valore','minimo']].values
        self.fit=Ridge(alpha=100.).fit(self.scale(x),y)
    def scale(self,x):return ((x-self.mu)/self.sd).clip(-4,4)
    def __call__(self,data):
        x=self.scale(matrix(data,self.kind,self.full))
        return x@self.fit.coef_.T+self.fit.intercept_
def build():
    data=join('origini');delay=join('ritorni');train=data.query('train==1 and durata in [5,10,21]');back=delay.query('train==1')
    test=data.query('train==0 and durata in [5,10,21]');wait=delay.query('train==0')
    allrows=[];allz=[];coefs=[];traces=[];models={}
    for month in sorted(test.mese.unique()):
        cut=min(pd.read_parquet('p11/'+m+'_te.parquet').groupby("mese").stima.min().loc[month] for m in areas)
        filt=train[train.ammesso<cut];second=back[back.ammesso<cut]
        assert filt.fine.max()<cut and second.fine.max()<cut and (filt.ammesso>filt.fine).all()
        group=test[test.mese==month].copy();wq=wait[wait.mese==month].copy()
        a=Model(filt,0);b=Model(second,1);c=Model(second,1,False)
        models[month]=(b,c)
        group[['p_netto','p_valore','p_minimo']]=a(group.to_dict('records'))
        wq[['p_netto','p_valore']]=b(wq.to_dict('records'))
        wq['p_senza']=c(wq.to_dict('records'))[:,1]
        allrows.append(group);allz.append(wq)
        traces.append(dict(mese=month,taglio=cut,ultima_fine=filt.fine.max(),ultima_ammessa=filt.ammesso.max(),n_valore=len(filt),n_attesa=len(second),origini=filt.groupby(['area','h']).ngroups,
          picchi=filt[filt.picco==1].groupby(['area','h']).ngroups,esempi_controllo=len(group)))
        for key,est in zip(['D','Z','Zsenza'],[a,b,c]):
            for i,beta in enumerate(est.fit.coef_):
                coefs.append(dict(mese=month,modello=key,uscita=i,intercetta=est.fit.intercept_[i],coef=beta.tolist(),mu=est.mu.tolist(),sd=est.sd.tolist()))
    pd.DataFrame(coefs).to_parquet(P/'coefficienti.parquet')
    save(traces,'addestramento')
    est=pd.concat(allrows,ignore_index=True);zr=pd.concat(allz,ignore_index=True)
    save(est[['area','mese','stima','azione','durata','effettiva','p_netto','p_valore','p_minimo','c1','c2','post1','post2','netto','valore','picco','completo']],'stime')
    save(zr[['area','mese','azione','passo','segnale','p_netto','p_valore','p_senza','attesa_netto','attesa_valore','attesa_c1','attesa_c2']],'stime_z')
    est.to_parquet(P/'test.parquet',index=False)
    return models
def measure(m):
    e,d,ix,j,w,q,fx,cap,mo,months,z,plan,path,dyn,score=load(m)
    est=pd.read_parquet(P/'test.parquet').query('area==@m')
    policy=pd.read_parquet('p11/previsioni.parquet',columns=['area','mese','azione','eta','vetoP']).query('area==@m and eta==0 and azione=="A"').set_index('mese')
    mm=mo[9:];mt=mm-ix;names=months[9:];s=mt[0]
    def delta(v):return np.diff(np.log(v[mt]))
    r0=delta(z['c1'][0]);strong=r0>=np.log(1.1);five=r0>=np.log(1.05)
    assert len(strong)==22
    with np.load(P/(m+'_conti.npz')) as prior:ref={sc:prior[sc+'_I150_-'] for sc in S}
    rows=defaultdict(list);stored={};cache={};diff={};memo={}
    def calc(ids,sc):
        key=sc,ids[s+ix-1:].tobytes()
        if key not in cache:cache[key]=path(ids,sc)
        return cache[key]
    def account(k):
        ids=j.copy();dec={}
        for u,month in enumerate(names):
            h=mm[u]-1;b=mm[u+1];v=est[est.mese==month]
            if k in ['Z','I150'] or v.empty:continue
            base=k[2:] if k.startswith('Z_') else ''
            trigger=k.startswith('Z');penal=k not in ['V0','D0','ZV0']
            col='p_minimo' if k=='Dmin' else 'p_valore' if penal else 'p_netto'
            if k not in ['D','D0','Dmin','ZD']:v=v[v.durata==21]
            if base:
                v=v[v.azione==base.split('_')[-1]]
                if v.empty or (base=='F_PC' and v.F.iloc[0]>0) or (base=='SoloP_A' and policy.loc[month,'vetoP']):continue
            if v.empty:continue
            row=v.loc[v[col].idxmax()].to_dict()
            if not base and row[col]<=0:continue
            act=row['azione'];a=plan(h,b,0,act);n=min(len(a),row['durata']);assert a is not None
            initial=n;why='termine'
            if trigger:
                # The hypothetical account follows the actually selected history until this decision.
                ids[h:h+n]=a[:n]
                paths={sc:calc(ids,sc) for sc in scs}
                model,without=models[month]
                for step in (range(5,n) if k=='Zgiorno' else (5,10,15)):
                    if step>=n:break
                    state=dyn(h,step,a,paths)
                    assert state['segnale']<d[b] and state['segnale']==d[h+step]
                    features=dict(**{key:row[key] for key in inputs+['area','azione']},**state)
                    pred=(without if k=='Zsenza' else model)([features])[0,int(penal)]
                    rows['segnali_z'].append(dict(area=m,metodo=k,mese=month,azione=act,**state,attesa_pb=pred,ritorno=int(pred<=0)))
                    if pred<=0:n=step;why='stima';break
                ids[h:h+initial]=j[h:h+initial]
            ids[h:h+n]=a[:n]
            dec[u]=(act,n,initial,why,row[col])
        return ids,dec
    for k in tags:
        ids,dec=account(k)
        stored[k+'_piano']=ids[ix:]
        for sc in S:
            v,o=calc(ids,sc)
            if k=='I150':
                with np.load(P/(m+'_conti.npz')) as prior:v=ref[sc];o=prior[sc+'_I150_-_ordini']
            zv=z[sc][0]
            if k!='I150':np.testing.assert_array_equal(v[:s+1],zv[:s+1])
            err,mc,book=tc.audit(e,o,ix,v*fx,sc,cap)
            stored[sc+'_'+k]=v;stored[sc+'_'+k+'_ordini']=o;stored[sc+'_'+k+'_libro']=book
            def metrics(y):
                r=delta(y);rz=delta(zv);dr=r-rz
                def part(p):
                    return dict(n_ord=sum(~p),ord_pct=compound(r[~p]),n_forti=sum(p),forti_pct=compound(r[p]),persi=sum(dr[p]< -1e-10) if p.any() else np.nan,
                     min_pp=min(100*(np.exp(r[p])-np.exp(rz[p]))) if p.any() else np.nan,
                     aggregato=int(y[-1]>zv[-1]+1.e-7 and dr[~p].sum()>1e-10 and dr[p].sum()>=-1e-10) if p.any() else np.nan,
                     pieno=int(y[-1]>zv[-1]+1.e-7 and dr[~p].sum()>1e-10 and (dr[p]>=-1.e-10).all() and dr[p].sum()>=-1.e-10) if p.any() else np.nan)
                return dict(saldo=y[-1],vsZ=y[-1]-zv[-1],vsI=y[-1]-ref[sc][-1],**part(strong),
                      **{'cinque_'+a:b for a,b in part(five).items()},**{'proprio_'+a:b for a,b in part(rz>=np.log(1.1)).items()},
                      dd_pct=100*(y/np.maximum.accumulate(y)-1).min(),stallo=eta(y).max())
            tag=dict(area=m,metodo=k,scenario=sc)
            rows['modelli'].append(dict(**tag,**metrics(v),cambi=len(dec),A=sum(a[0]=='A' for a in dec.values()),PC=sum(a[0]=='PC' for a in dec.values()),
                anticipi=sum(a[3]=='stima' for a in dec.values()),giorni=sum(a[1] for a in dec.values()),ordini=len(o),spese=np.sum(o['fee']/fx[o['day']-ix]),errore=err,cassa_min=mc))
            for u,month in enumerate(names):
                act,n,init,why,val=dec.get(u,('I150' if k=='I150' else 'Z',0,0,'',np.nan));h=mm[u]-1;t=h+n+S[sc][0]
                rows['mesi_modelli'].append(dict(**tag,mese=month,azione=act,durata=n,limite=init,motivo=why,previsione=val,
                    segnale=d[h+n].date() if n else None,apertura=d[t].date() if n and t<len(d)-1 else None,
                    contiguo=int(n>0 and h+n==mm[u+1]-1 and u+1 in dec),saldo=v[mt[u+1]],r_pct=100*np.expm1(delta(v)[u]),
                    Z_pct=100*np.expm1(delta(zv)[u]),forte=int(strong[u]),oltre5=int(five[u]),vsZ_pp=100*(np.exp(delta(v)[u])-np.exp(delta(zv)[u]))))
            if k not in ['Z','I150']:
                a1=1.e4*np.diff(np.log(v[s:]/zv[s:]))
                if a1.std()>1.e-10:diff[k,sc]=a1
    for L in (42,126):
        for (k,sc),mu,lo,hi,p,n in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
            rows['bande_modelli'].append(dict(area=m,metodo=k,scenario=sc,blocco=L,media_pb=mu,inf=lo,sup=hi,p_max=p,n=n))
    np.savez_compressed(P/(m+'_modelli.npz'),**stored)
    for k,v in rows.items():pd.DataFrame(v).to_parquet(P/(m+'_'+k+'.parquet'),index=False)
    print(m,'modelli ok',len(cache),flush=True)
    return list(rows)
if __name__=='__main__':
    models=build()
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(measure,areas))
    for k in keys[0]:save(join(k),k)
