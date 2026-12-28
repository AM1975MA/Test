from comune import *
def process(pair):
    g,m=pair;a=leggi(g,m);mo=a['mo'];d=pd.DatetimeIndex(a['days'])
    v=a['operativi'];nm=a['nomi_operativi'].tolist()
    with np.load(Q/f'seg_{g}_{m}.npz') as ar:
        np.testing.assert_equal(mo,ar['mo']);keep=ar['keep'];assert keep[ar['pairs']].all()
        act=ar['w'][:,:-1,1]>0
    f=a['orders'];idx=a['lim'];assert keep[f['id']].all()
    assert a['audit'][1]<1.e-7 and a['audit'][2]==24
    assert (a['pick']>=0).all() and (a['pick']<336).all()
    checks=0;rows=[];cash=[];how=[];annual=[]
    for j,k in enumerate(nm):
        if k.endswith('_F'):np.testing.assert_equal(v[j],a['grid'][a['pick'][j,0]])
        ii=a['pick'][j,25:]
        how.append([m,g,k,*np.bincount(ii//48,minlength=7),*((ii[:,None]>>np.array([3,2,1,0]))%2).sum(0)])
    for tag,n,t in [('centrale',nm,v),('mesi_tolti',a['pert_names'].tolist(),a['pert'])]+[(s,[b.split('@')[0] for b in a['stressnames'] if b.endswith('@'+s)],a['stress'][np.char.endswith(a['stressnames'],'@'+s)]) for s in ('vol1','vol10')]:
        for first,end,period in [(0,82,'tutto'),(25,82,'57'),(0,48,'2020-23'),(48,82,'2024-26')]:
            if tag!='centrale' and period!='tutto':continue
            u,w=mo[first],mo[end]
            for k,vals in zip(n,metric(t[:,u:w+1],d[u:w+1])):rows.append([m,g,period,tag,k,*vals])
    for y in range(7):
        l,r=mo[12*y],mo[min(82,12*y+12)]
        for k,vals in zip(nm,metric(v[:,l:r+1],d[l:r+1])):
            annual.append([m,g,2020+y,k,100*(v[nm.index(k),r]/v[nm.index(k),l]-1),*vals[1:]])
    r=mon(v,mo)
    for h,k in enumerate(mod):
        j=nm.index(k+'_C_F');u=nm.index(k+'_G_F');w=nm.index(k+'_K_F')
        b=a['pred'][h,0];assert np.isnan(b[:25]).all()
        for i in range(25,82):
            t=r[j,max(i-37,0):i-1]-r[w,max(i-37,0):i-1]
            assert abs(t.mean()-b[i])<1.e-13;checks+=1
        veto=b<=0.;valid=veto&np.array([act[h,i:j].any() for i,j in zip(mo,mo[1:])])
        delta=r[j]-r[w]
        cash.append([m,g,k,veto.sum(),valid.sum(),(veto&(delta<0)).sum(),(veto&(delta>0)).sum(),100*np.maximum(0,-delta[veto]).sum(),100*np.maximum(0,delta[veto]).sum(),100*(r[u]-r[j])[veto].sum(),100*(r[u]-r[j])[~veto].sum()])
    attr=pd.read_csv(Q/f'attr_{g}_{m}.csv')
    for i,k in enumerate(nm):
        x=f[idx[i]:idx[i+1]];rec=attr[(attr.metodo==k)&(attr.scenario=='cap_rit')].iloc[0]
        assert len(x)==rec.ordini and np.isclose(rec.costi,x['fee'].sum(),atol=1.e-7,rtol=0.)
    attr['gruppo']=g;attr['area']=m
    pp=[m,g,*a['audit'],len(f),checks,len(nm),len(a['grid']),len(a['stress']),len(a['pert'])]
    return rows,cash,how,annual,attr,pp
fields='CAGR maxDD Calmar Sortino'.split()
extra=[(k+'_'+d+'_'+j,k+'_C_'+j) for k in mod for d in 'KG' for j in ('F','T','R')]
extra+=[(k+'_'+d+'_R',k+'_'+d+'_T') for k in mod for d in 'CKG']
extra+=[(a+'_C_T',b+'_C_T') for a,b in step]
extra+=[(k+'_'+h+'T',k+'_'+h+'0') for k in ['R','DUE'] for h in 'WESD']
extra+=[(x+'_'+s+'_'+j,base) for x in mod+['MIX'] for s in 'CKG' for j in 'FTR']
def compare(df):
    out=[]
    for (m,per,sc),x in df.groupby(['area','periodo','scenario']):
        def block(k):
            a=x[x.metodo==k].set_index('gruppo').reindex(G)[fields].values
            assert np.isfinite(a).all();return a
        t={k:block(k) for k in x.metodo.unique()}
        for i,j in dict.fromkeys(pairs+extra):
            if i==j or i not in t or j not in t:continue
            diff=t[i]-t[j]
            h=diff[1:,2:];up=(h>1.e-9).all(1).sum();dn=(h< -1.e-9).all(1).sum();eq=(abs(h)<=1.e-9).all(1).sum()
            out.append([m,per,sc,i,j,*diff[0],*np.median(diff[1:],0),up,dn,eq,30-up-dn-eq])
    cols=['area','periodo','scenario','metodo','base',*fields,*['med_'+k for k in fields],'entrambi','peggio','pari','misti']
    return pd.DataFrame(out,columns=cols)
if __name__=='__main__':
    rows,liquido,choices,annual,att,audit=zip(*parallel(process,U))
    x=pd.DataFrame(sum(rows,[]),columns='area gruppo periodo scenario metodo CAGR maxDD Calmar Sortino'.split())
    prv('conti',x);a=pd.concat(att,ignore_index=True);prv('attriti',a)
    full=x.query("periodo=='tutto' and gruppo=='FULL'").copy()
    a['scenario']=a.scenario.replace('cap_rit','centrale')
    full=full.merge(a,on=['area','gruppo','scenario','metodo'],how='left',validate='one_to_one')
    assert full[full.scenario!='mesi_tolti'].ordini.notna().all()
    save('cataloghi',full);save('dettaglio_periodi',x.query("periodo!='tutto' and gruppo=='FULL'"))
    delta=compare(x)
    save('confronti',delta.query("periodo=='tutto' and scenario=='centrale'"))
    save('periodi',delta.query("periodo!='tutto'"))
    save('stress',delta.query("scenario!='centrale'"))
    li=pd.DataFrame(sum(liquido,[]),columns='area gruppo metodo veto attivi perdite_evitate rialzi_persi somma_perdite_evitate somma_rialzi_persi somma_veto somma_dopo'.split());save('liquidita',li)
    a=pd.DataFrame(sum(choices,[]),columns=['area','gruppo','metodo',*mod,'pari','ridotto','stretto','ritardo'])
    prv('scelte',a);save('gestione',a[a.gruppo=='FULL'])
    a=pd.DataFrame(sum(annual,[]),columns='area gruppo anno metodo rendimento maxDD Calmar Sortino'.split())
    prv('annuali',a);save('annuali',a[a.gruppo=='FULL'])
    a=pd.DataFrame(audit,columns='area gruppo simulazioni errore_NAV prefissi ordini stime_cassa operativi griglia stress perturbazioni'.split())
    save('verifica',a)
    print(a.sum(numeric_only=True))
