"""Calcolo di tutte le alternative senza classifica esterna."""
# Il nome del modulo locale non deve nascondere W19/conti.py.
from strategie import *
def work(g):
    pp,pred=select(g);ris=[];rk=[];scelte=[];cop=[]
    for m in M:
        z,mo,keep,plans,tab,righe,uni,rows,navm=crea(g,m,pp,pred)
        st=mo[48];en=mo[-1];init=mo[27];days=z.days
        data=dict(dates=days.values,mo=mo,interne=rows,prezzi_interni=navm,ammessi=uni)
        rk.extend([[g,m,*r] for r in righe])
        scelte.extend([[g,m,*r] for r in tab])
        l=C.raw[m][1];o=C.raw[m][3]
        available=keep&np.isfinite(l[o+st:o+en]).any(0)
        cop.append([g,m,keep.sum(),available.sum(),uni.sum(),min(a[3] for a in righe),max(a[3] for a in righe)])
        assert (~uni|available).all()
        for tag in [*controls,*test]:
            plan=plans[tag]
            for lab,x in zip(A.fields,plan):data[tag+'_'+lab]=x[st:en]
            for sc in stress:
                key=tag+'_'+sc
                v,f,limit,err,cash=run(m,plan,st,en,sc,True)
                assert keep[f['id']].all() and (f['day']<en).all() and (f['day']>=st).all()
                if sc=='base' and tag in ('N','G','J','L','B','V','A'):
                    cuts=mo[49:83] if tag=='N' else mo[[54,60,72,81]]
                    for c in cuts:
                        vv,ff=run(m,plan,st,c)
                        same(vv,v[:len(vv)]);same(ff,f[f['day']<c])
                data[key]=v;data[key+'_ord']=f
                ret=v[1:]/v[:-1]-1
                years=(days[en]-days[st]).days/365.2425
                ar=v[mo[[48,60,72,82]]-st];ar=100*(ar[1:]/ar[:-1]-1)
                dd=100*(v/np.maximum.accumulate(v)-1).min()
                cagr=100*((v[-1]/v[0])**(1/years)-1)
                cagr24=100*((v[mo[72]-st]/v[0])**(365.2425/(days[mo[72]]-days[st]).days)-1)
                a=f[f['qty']>0];i,j=a['day'],a['id'];qty=a['qty']
                med=conto.griglia(m,m=='TR')[5][i,j]
                vol=volume[m][i,j]
                w=plan[1][st:en];ids=plan[0][st:en]
                active=(w>0)&(ids<z.cash)
                cnt=active.sum(1)
                for col in range(1,ids.shape[1]):
                    cnt-=active[:,col]&((ids[:,col,None]==ids[:,:col])&active[:,:col]).any(1)
                ris.append([g,m,sc,tag,cagr,dd,v[-1],np.sqrt(252)*ret.mean()/ret.std(ddof=1),
                    np.sqrt(252)*ret.mean()/np.sqrt(np.mean(np.minimum(ret,0)**2)),
                    100*np.sqrt(252)*ret.std(ddof=1),len(f),len(a),int(f['stop'].sum()),f['fee'].sum(),limit,err,cash,
                    *ar,cagr24,np.unique(j).size,np.unique(ids[active]).size,cnt.mean(),w.sum(1).mean(),
                    sum(~(vol>0)),sum((vol>0)&(qty>vol)),sum(qty>.01*med+1.e-9),int((np.abs(np.diff(w,axis=0))>1.e-12).any(1).sum())])
        np.savez_compressed(out/f'{g}_{m}.npz',**data)
    print(g,flush=True)
    return ris,rk,scelte,cop
if __name__=='__main__':
    check=pd.read_csv(out/'repliche.csv')
    assert len(check)==1116 and check.erroreNAV.max()<1e-6
    volume={}
    for m in M:
        days=pd.DatetimeIndex(conto.carica(m)['dates'])
        if m=='TR':
            with np.load(root/'conto_TR/barre.npz') as z:volume[m]=z['raw'][:,:,4].copy()
        else:
            with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as z:
                ii=pd.DatetimeIndex(z['dates']).get_indexer(days);assert ii.min()>=0
                volume[m]=z['volume'][ii]
    res=launch(work)
    headers={'conti':'gruppo area scenario metodo CAGR maxDD saldo Sharpe Sortino vol ordini acquisti stop costi limitati erroreNAV cassaMin anno24 anno25 anno26 CAGR24_25 comprati proposti posizioni budget noVolume oltreVolume oltre1pct cambiPeso',
    'graduatoria':'gruppo area decisione dati taglio ammessi wM wQ wT id1 id2 peso1 peso2',
    'decisioni':'gruppo area mese taglio gap percorso fattoreV quotaL scoreB scoreL',
    'copertura':'gruppo area catalogo osservabili graduati minimo massimo'}
    for i,(name,cols) in enumerate(headers.items()):
        df=pd.DataFrame([r for x in res for r in x[i]],columns=cols.split())
        df.to_csv(out/(name+'.csv'),index=False,float_format='%.16g')
        print(name,len(df))
