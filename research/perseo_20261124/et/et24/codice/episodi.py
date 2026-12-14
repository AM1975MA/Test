"""I passaggi sono coppie di stati osservati a distanza di tre barre."""
from stima import *
def main():
    prof=[];cmp=[];items=[];series=[]
    for m in MK:
        a=carica(m);d,names,cl,op=dati(m)
        ix=np.load(OUT/f'{m}_indici.npy')
        for h in HOR:
            pr=np.load(OUT/f'{m}_{h}.npz')['singolo']
            y=a['r'+str(h)][ix]
            ok=np.isfinite(y+pr[:,1,0])
            z=ix[ok];past=a['past'][z];ret=y[ok]
            t=pd.DataFrame(dict(i=a['i'][z],j=a['j'][z],mo=a['mo'][z],tr=10*a['prev'][z]+a['state'][z],
               past=past,up_past=1.*(past>0),fut=ret,up=1.*(ret>0),
               excess=ret-pr[ok,1,1],error_up=1.*(ret>0)-pr[ok,1,0]))
            col=['past','up_past','fut','up','excess','error_up']
            desc=t.groupby('tr').agg(n=('i','size'),dates=('i','nunique'),etf=('j','nunique'))
            x=desc.join(t.groupby('tr')[col].mean()).reset_index()
            prof.append(x.assign(market=m,h=h))
            sub=t[t.tr.isin([78,88,77])].copy()
            if h==21:
                g=t.groupby(['j','tr'])
                u=g.agg(n=('i','size'),mesi=('mo','nunique')).join(g[col].mean()).reset_index()
                u['ticker']=names[u.j];items.append(u.drop(columns='j').assign(market=m))
                series.append(sub[sub.tr==78].assign(date=lambda z:d[z.i],ticker=lambda z:names[z.j],market=m).drop(columns=['i','j','mo']))
            for unit in ['i','j']:
                avg=sub.groupby([unit,'tr'])[col].mean()
                for ctrl in [88,77]:
                    o1=avg.xs(78,level=1);o2=avg.xs(ctrl,level=1);use=o1.index.intersection(o2.index)
                    v=o1.loc[use];w=o2.loc[use]
                    row=dict(market=m,h=h,unit='data' if unit=='i' else 'strumento',control=ctrl,n=len(use))
                    for f in col:
                        row[f+'_78']=v[f].mean();row[f+'_ctrl']=w[f].mean();row[f+'_diff']=(v[f]-w[f]).mean()
                    cmp.append(row)
        print(m,len(items[-1]))
    salva(pd.concat(prof),'transizioni.csv')
    salva(pd.DataFrame(cmp),'controlli78.csv')
    salva(pd.concat(items),'transizioni_etf.csv.gz')
    salva(pd.concat(series),'episodi78.csv.gz')
if __name__=='__main__':main()
