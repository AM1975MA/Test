from common import *
from tc02 import U
from scipy.stats import rankdata
from pathlib import Path
assert __debug__
def rebuild(m):
    h=21;f=pd.read_parquet(U/f'{m}_{h}_b.parquet');s=pd.read_parquet(U/f'{m}_{h}.parquet')
    b=pd.read_parquet(U/f'{m}_giorni_b.parquet')[h]
    f['y']=s.y
    f=f.loc[f.comune & f.data.isin(b.index[b.delta.notna()])].sort_values(['data','j'])
    rng=np.random.default_rng(seed+h);rows=[]
    for date,g in f.groupby('data'):
        n=len(g);tie=rng.random(n);rng.random(n)
        x=g.freq.values;y=g.y.values*1e4;j=g.j.values
        a=np.lexsort((tie,x))[::-1];c=np.lexsort((tie,g.mom.values))[::-1]
        rows.append(dict(area=m,data=date,i=b.index.get_loc(date),n=n,j=j[a[0]],jm=j[c[0]],C=y[a[0]],M=y[c[0]],G=y.mean(),
                      C3=y[a[:3]].mean(),M3=y[c[:3]].mean()))
    d=pd.DataFrame(rows)
    prev=pd.read_parquet(P/'eventi.parquet').query("area==@m and H==21 and metodo=='grezzo'")
    for col,name in zip(['i','j','C','M'],['i','j','evento','momentum']):np.testing.assert_allclose(d[col],prev[name])
    for a,c in [('C','G'),('M','G'),('C','M'),('C3','M3'),('C3','G'),('M3','G')]:d[a+'_'+c]=d[a]-d[c]
    d['fase']=d.i%21
    return d,b.index
def costs(d):
    with np.load('data/sim8/TR_mercato.npz') as z:
        cal=pd.DatetimeIndex(z['days']);op,vol,med,valid,div=[z[k] for k in ['op','vol','med','ok','div']]
    t=cal.get_indexer(d.data);assert t.min()>=0;rows=[];cash=div.cumsum(0)
    for lag in (1,2):
        a=t+lag;b=a+21;ok=b<len(cal)
        for frac,bp in [(.1,15),(.01,30)]:
            v=d[ok].copy();q=a[ok];r=b[ok];fee=bp/1e4
            for key,tag in [('j','C'),('jm','M')]:
                j=v[key].to_numpy()
                u=op[q,j];w=op[r,j];income=cash[r,j]-cash[q,j]
                if lag==1:np.testing.assert_allclose(1e4*((w+income)/u-1),v[tag],atol=1.e-7)
                lots=np.floor(9999/(u*(1+fee)))
                cap=lambda s:np.floor(frac*np.nan_to_num(np.minimum(vol[s,j],med[s,j])))
                num=np.where(valid[q,j],np.minimum(cap(q),lots),0)
                exit_ok=valid[r,j]&(num<=cap(r))
                invest=(num>0)&exit_ok
                pnl=num*(w*(1-fee)+income-u*(1+fee))-2
                v[tag+'net']=np.where(invest,pnl,np.nan)
                v[tag+'zero']=num==0
                v[tag+'blocco']=(num>0)&~exit_ok
                v[tag+'size']=num*u/1e4
            v.to_parquet(P/f'tc07_ops_{lag}_{bp}.parquet',index=False)
            for phase in ['tutte','zero']:
                g=v if phase=='tutte' else v[v.fase==0]
                z=g.dropna(subset=['Cnet','Mnet'])
                rows.append(dict(lag=lag,bp=bp,fase=phase,n=len(g),comuni=len(z),fuori_serie=int((~ok).sum()),
                    ingressi_mancati_C=g.Czero.sum(),ingressi_mancati_M=g.Mzero.sum(),uscite_bloccate_C=g.Cblocco.sum(),uscite_bloccate_M=g.Mblocco.sum(),
                    quota_C=z.Csize.mean(),quota_M=z.Msize.mean(),C_pb=z.Cnet.mean(),M_pb=z.Mnet.mean(),delta_pb=(z.Cnet-z.Mnet).mean(),
                    mediana_pb=(z.Cnet-z.Mnet).median(),positivi=(z.Cnet>z.Mnet).mean()))
    return rows
def run():
    rows=[];sens=[];unc=[];daily=[]
    fields=['C_G','M_G','C_M','C3_M3','C3_G','M3_G']
    for m in areas:
        d,idx=rebuild(m);daily.append(d)
        if m=='TR':write(costs(d),'tc07_costi')
        for period,g in [('tutte',d),('comune',d[d.data>='2024-04-01']),('fase_zero',d[d.fase==0]),*list(d.groupby(d.data.dt.year))]:
            rows.append(dict(area=m,periodo=period,n=len(g),inizio=g.data.min(),fine=g.data.max(),coincidenti=(g.j==g.jm).sum(),
                     media_n=g.n.mean(),mediana=g.C_M.median(),successo=(g.C_M>0).mean(),**g[['C','M','G','C3','M3']+fields].mean().to_dict()))
        instruments=np.union1d(d.j,d.jm);quarter=d.data.dt.to_period('Q')
        masks={'ETF':[(d.j!=j)&(d.jm!=j) for j in instruments],'trimestre':[quarter!=q for q in quarter.unique()]}
        for what,arr in masks.items():
            total=d[fields].sum().values
            data=d[fields].values;mask=np.array(arr)
            cnt=mask.sum(1);mu=mask@data/cnt[:,None]
            for k,name in enumerate(fields[:3]):
                ix=mu[:,k].argmin()
                sens.append([m,what,name,len(arr),cnt[ix],mu[ix,k],mu[:,k].max(),int((mu[:,k]>0).sum())])
        z=d.set_index('data')[fields].reindex(idx);z=z.loc[z.first_valid_index():z.last_valid_index()]
        # Esclude tutte le finestre contigue di 63 sedute di segnale.
        n=z.count()-z.notna().rolling(63).sum()
        drop=(z.sum()-z.fillna(0.).rolling(63).sum())/n
        for key in fields[:3]:
            a=drop[key].dropna();sens.append([m,'63_sedute',key,len(a),n.loc[a.idxmin(),key],a.min(),a.max(),(a>0).sum()])
        for l in [42,126]:
            for key,mu,lo,hi,pv,n in zip(fields,*bands(z,l)):
                unc.append([m,l,key,mu,lo,hi,pv,n])
    pd.concat(daily).to_parquet(P/'tc07.parquet',index=False)
    write(rows,'tc07');write(pd.DataFrame(sens,columns='area esclusione misura tentativi restanti_min media_min media_max positivi'.split()),'tc07_esclusioni')
    write(pd.DataFrame(unc,columns='area blocco misura media inf sup p_max rep'.split()),'tc07_bande')
    print(pd.DataFrame(rows).query("area=='TR' or periodo in ['tutte','comune']")[['area','periodo','n','coincidenti','C','M','G','C_G','M_G','C_M','C3_G','M3_G','C3_M3','mediana','successo']].round(2).to_string(index=False))
    for f in ['esclusioni','bande','costi']:
        d=pd.read_csv(R/f'tc07_{f}.csv')
        print((d[d.area=='TR'] if 'area' in d else d).round(3).to_string(index=False))
if __name__=='__main__':run()
