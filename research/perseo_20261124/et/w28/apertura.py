"""W28B. Accesso delle serie meno frequenti alle tre graduatorie di Ridge."""
from strategie import *
from pathlib import Path
w=root/'W28'
def allarga(hist,old):
    assert len(hist)==127
    seen=np.isfinite(hist);count=seen.sum(0)
    dense,raw=old
    ext=(seen[-1]&(count>=21)&seen[:8].any(0))&~dense
    val=raw.copy()
    if ext.any():
        good=seen[:,ext];x=hist[:,ext];t=np.arange(127)[:,None]
        first=good.argmax(0)
        pos=np.maximum.accumulate(np.where(good,t,-1),axis=0)
        ix=np.arange(ext.sum())
        prev=np.maximum(pos,first)
        prices=x[prev,ix]
        d=np.diff(prices,axis=0)/np.sqrt(np.maximum(1,np.diff(prev,axis=0)))
        d[np.diff(prev,axis=0)==0]=np.nan
        # Rendimenti per intervalli osservati. Gli estremi di decisione sono già chiusi.
        changes=[prices[-1]-prices[-1-j] for j in (5,21,63,126)]
        z=changes+[np.nanstd(d[-21:],0),np.nanstd(d,0),prices[-1]-prices[-63:].max(0),
            np.nanmean(np.minimum(d,0)**2,0)**.5,np.nanmean(np.where(np.isfinite(d[-63:]),d[-63:]>0,np.nan),0)]
        val[ext]=np.column_stack(z)
    return dense,dense|ext,val,np.where(ext,np.sqrt(count/127.),1.)
def normal(features):
    r=rankdata(features,axis=0,nan_policy='omit')
    return np.nan_to_num((r/np.nanmean(r,axis=0)-1)*np.sqrt(3))
def on_reference(features,dense):
    # La parte densa deve coincidere bit per bit con il ranking W23.
    a=features[dense];res=np.zeros_like(features)
    res[dense]=normal(a)
    for k in range(features.shape[1]):
        ref=np.sort(a[np.isfinite(a[:,k]),k])
        z=features[:,k];ok=(~dense)&np.isfinite(z)
        if len(ref) and ok.any():
            lo=ref.searchsorted(z[ok]);hi=ref.searchsorted(z[ok],'right')
            # Midrank all'interno di un gruppo pari, interpolazione negli interstizi.
            res[ok,k]=((lo+hi+1)/(len(ref)+1)-1)*np.sqrt(3)
    return res
def estendi(g,m,old,keep,mo):
    l=C.raw[m][1];o=C.raw[m][3]
    book=[];stat=[];fut=[];aa=[];bp=[];coefs=[];dates=[]
    dense_all=np.zeros(len(keep),bool);full_all=dense_all.copy()
    summaries=[];trail=[];off=0
    for i,day in enumerate(mo[:-1]+1):
        h=day+o
        dense,ext,raw,quality=bank[m][i]
        ids=np.flatnonzero(ext&keep);local=dense[ids]
        x=normal(raw[ids])
        if i>=48:
            dense_all|=dense&keep;full_all|=ext&keep
        while fut and fut[0][0]+26<=h:
            j,z,u=fut.pop(0)
            target=l[j+21,z]-l[j,z]
            ok=np.isfinite(target);n=ok.sum()
            if n<=10:continue
            u=u[ok];v=u-u.mean(0)
            score=P.ranking.rank(target[ok])
            stat.append((v.T@v/n,v.T@score/n,j+21))
        fut.append((h,ids,x))
        if len(stat)<12:continue
        gram=np.mean([v[0] for v in stat],0);rhs=np.mean([v[1] for v in stat],0)
        beta=np.array([np.linalg.solve(gram+t*np.eye(9),rhs) for t in (.1,.01,1.)])
        assert stat[-1][2]<=h-5
        assert old['I'][off]==day and keep[ids].all()
        orig=old['pair'][off];prev=old['betas'][off]
        pscore=on_reference(raw[ids],local)@prev.T
        same(ids[local][np.argsort(-pscore[local],axis=0,kind='stable')[:2].T],orig)
        pairs=[]
        for sc in [x@beta.T,pscore]:
            id2=ids[np.argsort(-sc*quality[ids,None],axis=0,kind='stable')[:2].T]
            assert keep[id2].all()
            pairs.append(id2)
        r,s=pairs
        if not (ext&~dense&keep).any():same(s,orig)
        if i>=48:
            summaries.append([g,m,i,int(day),h-stat[-1][2],len(stat),local.sum(),len(ids),
                np.sum((r!=orig).any(1)),np.sum((s!=orig).any(1)),np.sum(~dense[r]),np.sum(~dense[s])])
        aa.append(r);bp.append(s);coefs.append(beta);dates.append(day);off+=1
    same(dates,old['I'])
    if m=='USA' and not (full_all&~dense_all).any():
        same(aa,old['pair']);same(bp,old['pair'])
    return np.array(aa),np.array(bp),np.array(coefs),dense_all,full_all,summaries
def work(g):
    pp,pred=select(g);report=[];pan=[];counts=[]
    for m in M:
        z=model.market(m);d=z.days;mo=np.flatnonzero(~d.to_period('M').duplicated())
        init=mo[27];st=mo[48];en=mo[-1];keep=U[f'{g}_{m}_B']
        aa,bp,beta,dense,ext,summaries=estendi(g,m,pp[m],keep,mo)
        report.extend(summaries)
        l=C.raw[m][1];o=C.raw[m][3]
        valid=keep&np.isfinite(l[o+st:o+en]).any(0)
        same(valid,ext)
        data=dict(mo=mo,dates=d.values,dense=dense,estesa=ext,ba=aa,bp=bp,coefficienti=beta,orig=pp[m]['pair'])
        plans={}
        for tag,pairs in [('BA',aa),('BP',bp)]:
            p=dict(pp[m],pair=pairs)
            D,R,F,R0=W.form(m,p,pred,keep)
            plans[tag]=banda(F,init)
            if tag=='BA':
                v,f=run(m,F,init,mo[80]);assert keep[f['id']].all()
                data['interna_F']=v;sx=np.ones(z.n)
                for i in range(48,82):
                    a,b,c=mo[i-1],mo[i],mo[i+1];assert b-a>=18
                    t=v[a-init-63:a-init+1]
                    sx[b:c]=min(1.,.25/max(1e-10,np.std(t[1:]/t[:-1]-1,ddof=1)*np.sqrt(252)))
                    vv,ff=run(m,F,init,a)
                    same(vv,v[:len(vv)]);same(ff,f[f['day']<a])
                data['scala']=sx
                plans['VA']=W.scale(plans[tag],sx)
        with np.load(out/f'{g}_{m}.npz') as prev:
            oldbuy=prev['B_base_ord'];oldbuy=set(oldbuy['id'][oldbuy['qty']>0])
            for tag in ['BA','BP','VA']:
                plan=plans[tag]
                for lab,x in zip(A.fields,plan):data[tag+'_'+lab]=x[st:en]
                assert np.r_[keep,True,True][plan[0][st:en]].all()
                for sc in stress:
                    key=tag+'_'+sc
                    v,f,lim,err,cash=run(m,plan,st,en,sc,True)
                    assert keep[f['id']].all() and f['day'].max()<en
                    if m=='USA':
                        k=('V' if tag=='VA' else 'B')+'_'+sc
                        same(v,prev[k]);same(f,prev[k+'_ord'])
                    if sc=='base':
                        for j in mo[[50,60,72,80]]:
                            vn,fn=run(m,plan,st,j)
                            same(vn,v[:len(vn)]);same(fn,f[f['day']<j])
                        slots=(plan[0][st:en]!=prev['B_ids']).any(1)
                        change=(np.abs(plan[1][st:en]-prev['B_w'])>1e-12).any(1)
                        buy=f['id'][f['qty']>0]
                        counts.append([g,m,tag,keep.sum(),dense.sum(),ext.sum(),len(set(buy)),len(set(buy)-oldbuy),
                            len(set(buy[~dense[buy]])),slots.sum(),change.sum()])
                    data[key]=v;data[key+'_ord']=f
                    ret=v[1:]/v[:-1]-1
                    ar=v[mo[[48,60,72,82]]-st];ar=100*(ar[1:]/ar[:-1]-1)
                    ann=lambda i:100*((v[mo[i]-st]/v[0])**(365.2425/(d[mo[i]]-d[st]).days)-1)
                    pan.append([g,m,sc,tag,ann(82),100*(v/np.maximum.accumulate(v)-1).min(),v[-1],
                        np.sqrt(252)*ret.mean()/ret.std(ddof=1),np.sqrt(252)*ret.mean()/np.sqrt(np.mean(np.minimum(ret,0)**2)),
                        100*np.sqrt(252)*ret.std(ddof=1),len(f),sum(f['qty']>0),f['stop'].sum(),f['fee'].sum(),lim,err,cash,*ar,ann(72)])
        np.savez_compressed(out/f'est_{g}_{m}.npz',**data)
    print(g,flush=True)
    return report,pan,counts
if __name__=='__main__':
    setup();bank={}
    for m in M:
        z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
        hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        bank[m]=[allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        res=pool.map(work,groups,chunksize=1)
    for i,(name,cols) in enumerate([('est_mesi','gruppo area mese giorno embargo gruppi ammessi_base ammessi_estesi coppie_BA coppie_BP extra_BA extra_BP'),
        ('est_conti','gruppo area scenario metodo CAGR maxDD saldo Sharpe Sortino vol ordini acquisti stop costi limitati erroreNAV cassaMin anno24 anno25 anno26 CAGR24_25'),
        ('est_copertura','gruppo area metodo candidati standard estesi acquistati nuovi mai_standard giorniNomi giorniPesi')]):
        a=pd.DataFrame([r for part in res for r in part[i]],columns=cols.split())
        a.to_csv(out/(name+'.csv'),index=False,float_format='%.16g')
        print(name,len(a))
