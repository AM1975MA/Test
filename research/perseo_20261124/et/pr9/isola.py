"""Isolare coppia e pesi relativi, conservando la gestione di un altro percorso."""
from casi import *
def main():
    p=getp();b,fn=hist(p);z=init(b,p);x=np.load(P/'storico.npz')
    bs=pd.read_csv(R/'priv6/mesi.csv').iloc[:82].blocco.to_numpy()
    ar={};out=[];events=[]
    def calc(label,a,m,short=False):
        z.mode=m['mode'];z.shock=m['shock'];z.cap=m['cap']
        plan=(a['j'],a['w'],m['q'])
        diff=((a['j']!=x['j'])|(a['w']!=x['w'])).any(1)
        for l in '210':
            y,o=ct.verify(z,plan,'n'+l)
            if a is m:
                np.testing.assert_equal(y,m['y'+l]);np.testing.assert_equal(o,m['o'+l])
            if label=='titoli_monte':assert not np.isin(o['id'],info()).any()
            r=np.diff(np.log(y[x['mo']]))
            result=dict(prova=label,ritardo=int(l),giorni_coppia=diff.sum(),saldo=y[-1],vantaggio_storico=x['y'+l][-1]-y[-1],ordini=len(o),**{'r'+str(k):100*np.expm1(r[bs==k].sum()) for k in [22,47,13]})
            (events if short else out).append(result)
            ar[label+l]=y;ar[label+l+'o']=o
            if not short and l=='2' and label.startswith(('titoli_','gestione_')):
                (P/'tc'/(label+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),benchmark_sharpe=0,mar=0,periods_per_year=252)))
    calc('storico',x,x)
    for k in ['mensile','no_F7','monte']:
        y=np.load(P/(k+'.npz'))
        calc(k,y,y);calc('titoli_'+k,y,x);calc('gestione_'+k,x,y)
    for i in p.index[p.date.str[:7].duplicated()&(p.index>1)]:
        k='salta_'+p.date[i];y=np.load(P/(k+'.npz'))
        a={f:x[f].copy() for f in ['j','w']}
        ix=slice(b.ix[i],b.ix[i+1])
        for f in a:a[f][ix]=y[f][ix]
        calc(k,a,x,True)
    save(out,'incroci');save(events,'brevi')
    assert len(ar)==198
    np.savez_compressed(P/'isolamenti.npz',**ar)
    print(pd.DataFrame(out).query('ritardo==2').round(2).to_string(index=False))
    df=pd.DataFrame(events).pivot(index='prova',columns='ritardo',values='vantaggio_storico').round(2)
    print(df.round().astype(int).to_string(),(df>0).sum(),(df>0).all(axis=1).sum())
if __name__=='__main__':main()
