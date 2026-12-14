from base import *
def prove(m,df):
    days,names,cl,op,vol=prezzi(m); s=days.get_indexer(df.date)-1;j=names.get_indexer(df.ticker)
    pos=np.minimum(s[:,None]+np.arange(-25,6),len(days)-1)
    raw=cl[pos,j[:,None]]
    ok=(s+5<len(days))&(raw>0).all(1)&df.two5.notna().to_numpy()
    df=df[ok].copy();j=j[ok];s=s[ok]; log=np.log(raw[ok])
    hist=log[:,:26]
    sig=std(np.log(cl)-lag(np.log(cl)),63,50)[s,j]
    assert np.isfinite(sig).all()
    weights=np.arange(-10.,11.)/770.
    old=np.column_stack([hist[:,k:k+21]@weights for k in range(1,6)])
    sign=np.sign(old[:,-1]);assert np.array_equal(sign,np.sign(df.v))
    zero=np.column_stack([np.column_stack([hist[:,5+k:],np.repeat(hist[:,[-1]],k,axis=1)])@weights for k in range(1,6)])
    a=np.tril(np.array([np.pad(weights[-k:],(0,5-k)) for k in range(1,6)]))
    def eval_paths(dx):
        vf=zero[:,None,:]+dx@a.T
        opposite=(vf-old[:,None,:])*sign[:,None,None]<0
        return (opposite[:,:,1:]&opposite[:,:,:-1]).any(axis=2).mean(1)
    df['reale']=eval_paths((log[:,26:]-hist[:,[-1]])[:,None,:])
    assert np.array_equal(df.reale,df.two5)
    df['piatto']=eval_paths(np.zeros((len(df),1,5)))
    rng=np.random.default_rng(20261214)
    draws=rng.standard_normal((512,5)).cumsum(axis=1)
    simulated=[]
    for i in range(0,len(df),500):
        vf=zero[i:i+500,None,:]+sig[i:i+500,None,None]*(draws@a.T)[None,:,:]
        opp=(vf-old[i:i+500,None,:])*sign[i:i+500,None,None]<0
        simulated.extend((opp[:,:,1:]&opp[:,:,:-1]).any(axis=2).mean(1))
    df['casuale']=simulated
    df['scarto']=df.reale-df.casuale
    return df
def sintetico():
    # Componente J normalizzata: fase stazionaria con piccola oscillazione poi impulso o gradino.
    hist=.18*np.sin(np.arange(252)*.6);out=[]
    for test,z in [('Impulso',np.r_[4.,np.zeros(19)]),('Gradino',np.full(20,4.))]:
        x=np.r_[hist,z][:,None]
        for rule,y in [('Libero',x),('Kalman',kal(x,False)),('Robusto',kal(x,True))]:
            for i,val in enumerate(y[252:,0]):out.append(dict(test=test,method=rule,day=i+1,reading=val))
    save(pd.DataFrame(out),'impulsi.csv')
def main():
    dd=pd.read_csv(O/'giorni.csv.gz',parse_dates=['date'])
    df=pd.concat([prove(m,g) for m,g in dd[((dd.prev==1)&dd.oct.isin([1,3]))|((dd.prev==5)&dd.oct.isin([5,7]))].groupby('market')])
    cols=['reale','piatto','casuale','scarto','inv5','slow5','ret5']
    out=df.groupby(['market','prev','oct']).agg(n=('ticker','size'),**{k:(k,'mean') for k in cols}).reset_index()
    save(out,'placebo.csv'); print(out.round(4).to_string(index=False))
    save(df[K+['prev','oct']+cols],'placebo_linee.csv.gz');sintetico()
if __name__=='__main__':main()
