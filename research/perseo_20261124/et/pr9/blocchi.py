from sintesi import *
def main():
    data=[]
    for f in ['confronto','revisioni']:
        data+=pd.read_csv(O/(f+'.csv')).query('ritardo==2').prova.tolist()
    assert len(data)==44 and data[0]=='storico'
    g=np.load(P/'storico.npz')['y2'];n=len(g)-1
    rng=np.random.default_rng(9027)
    cols=(rng.integers(0,n,(4999,(n+62)//63,1))+np.arange(63))%n
    cols=cols.reshape(4999,-1)[:,:n]
    seen={};rows=[]
    for k in data:
        if k=='cassa_PR7':y=np.load(R/'priv7/incroci.npz')['FULL_2_meno3']
        elif k=='sostituti_PR7':y=np.load(R/'priv7/proxy.npz')['FULL_tolti2']
        else:y=np.load(P/(k+'.npz'))['y2']
        name=seen.setdefault(y.tobytes(),k)
        if name!=k:rows.append(dict(prova=k,duplicato_di=name));continue
        rel=np.diff(np.log(y))-np.diff(np.log(g))
        vals=100*np.expm1(rel[cols].sum(1));a,b,c=np.quantile(vals,[.025,.50,.975])
        rows.append(dict(prova=k,duplicato_di='',storico=100*(y[-1]/g[-1]-1),q025=a,mediana=b,q975=c,supera_pct=100*(vals>1e-10).mean()))
    save(rows,'blocchi')
    print(len(seen));print(pd.DataFrame(rows).head(21).round(2).to_string(index=False))
if __name__=='__main__':main()
