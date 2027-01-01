from base import *
from predict import read
from stats import periods,group,ratio

def main():
    x=pd.read_parquet(P/'esiti.parquet')
    y=pd.read_parquet(P/'mensili_conti.parquet')
    y=y[y.sc=='c1'].pivot(index=['area','gruppo','mese'],columns='metodo',values='r').add_prefix('conto_').reset_index()
    dx=x.merge(y,on=['area','gruppo','mese'],validate='one_to_one')
    sens=pd.read_csv(O/'sensibilita.csv')
    months=[];rows=[];alt=[]
    for m in AREAS:
        with np.load(f'data/sim8/{m}_mercato.npz') as e:
            d=pd.DatetimeIndex(e['days']);ix=e['mo'][24:-1]-1
        for g in G:
            t=dx[(dx.area==m)&(dx.gruppo==g)].sort_values('mese').copy()
            np.testing.assert_array_equal(pd.to_datetime(t.chiusura).to_numpy(),d[ix].to_numpy())
            with np.load(P/'conti'/f'{key(m,g)}.npz') as c:z=c['c1Z']
            t['dist']=100*(z[ix]/np.maximum.accumulate(z)[ix]-1)
            t['sotto']=t.dist<0
            t['sedute']=ix-np.maximum.accumulate(np.where(z>=np.maximum.accumulate(z),np.arange(len(z)),0))[ix]
            assert ((t.sedute>0)==t.sotto).all()
            if g=='FULL':
                _,a=read(m,g)
                with np.load(P/'previsioni'/f'{key(m,g)}.npz') as pred:
                    for case in a:
                        i=case['t']
                        if i not in ix:continue
                        name=d[i+1].strftime('%Y-%m')
                        b=sens[(sens.area==m)&(sens.mese==name)].iloc[0]
                        ids=pred[f'{i}_R'];selected=np.isin(case['j'],ids)
                        ret=case['r']
                        assert selected.sum()==2 and abs(ret[selected].mean()-b.R)<1.e-7
                        alt.append(dict(area=m,mese=name,base=(ret>b.limite).mean()*100,alt=(ret>b.alt).mean()*100,
                          scelte=int((ret[selected]>b.limite).sum()),scelte_alt=int((ret[selected]>b.alt).sum()),diversi=int(((ret>b.limite)!=(ret>b.alt)).sum()),n=len(ret)))
            months.append(t[['area','gruppo','mese','dist','sedute','sotto','conto_Z','conto_R','conto_R2']])
            for p in periods:
                u=group(t,p);v=u[u.sotto]
                if v.empty:continue
                ixk=np.argsort((v.R-v.media).to_numpy())[:-3]
                q=v.iloc[ixk]
                rows.append(dict(area=m,gruppo=g,periodo=p,n=len(u),sotto=len(v),sedute=v.sedute.median(),media=v.media.mean(),top=v.top.mean(),scelta=v.R.mean(),extra=(v.R-v.media).mean(),
                  cattura=ratio(v.R-v.media,v.top-v.media),senza3=ratio(q.R-q.media,q.top-q.media),batte=(v.R>v.media+1.e-10).sum(),
                  Z=v.conto_Z.mean(),R=v.conto_R.mean(),R2=v.conto_R2.mean(),batteZ=(v.conto_R2>v.conto_Z+1.e-10).sum()))
    result=pd.DataFrame(rows);month=pd.concat(months);alt=pd.DataFrame(alt)
    assert len(month)==5394 and len(alt)==174
    result.to_parquet(P/'stagnazione.parquet',index=False)
    month.to_parquet(P/'sotto_massimo.parquet',index=False)
    save(result[result.gruppo=='FULL'],'stagnazione')
    save(month[month.gruppo=='FULL'],'sotto_massimo')
    save(result[result.gruppo!='FULL'].groupby(['area','periodo']).agg(n=('gruppo','size'),mesi=('sotto','median'),positive=('cattura',lambda a:(a>0).sum()),positive_senza3=('senza3',lambda a:(a>0).sum()),mediana=('cattura','median'),vantaggi=('R2',lambda a:(a>result.loc[a.index,'Z']).sum())).reset_index(),'meta_stagnazione')
    save(alt.groupby(['area',np.where(alt.mese<'2025','2022-24','2025-26')]).agg(mesi=('mese','size'),base=('base','mean'),alt=('alt','mean'),scelte=('scelte','sum'),scelte_alt=('scelte_alt','sum'),diversi=('diversi','sum'),n=('n','sum')).rename_axis(['area','periodo']).reset_index(),'rialzi')
if __name__=='__main__':main()
