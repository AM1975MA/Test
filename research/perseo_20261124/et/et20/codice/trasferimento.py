from piani import *
from prepara import window,carica
from attribuzione import make
def grid(m,cal):
    g=pd.read_csv(O/('scambio_'+cal+'_'+m+'.csv.gz'),float_precision='round_trip')
    w=2.**(np.arange(-20,1)/7)
    a=np.angle(w@np.exp(2j*np.pi*np.arange(-20,1)/21))
    g['Dc']=g.D*np.cos(a)-g.Im*np.sin(a) if 'Im' in g else np.nan
    if cal=='Inizio':
        x=leggi(m).query("src=='Archivio'")
        assert np.array_equal(x.ticker.to_numpy(),g.ticker.to_numpy())
        g['Dc']=x.Dc.to_numpy()
    return g
def pairs(x,name):
    sel=x[np.isfinite(x[name])&(abs(x[name])>1.e-12)]
    out=[]
    for mo,t in sel.groupby('mo'):
        for forecast in [-1,1]:
            a=t.r[(t.direction>0)&(t[name]*forecast>0)].to_numpy()
            b=t.r[(t.direction<0)&(t[name]*forecast<0)].to_numpy()
            if not len(a) or not len(b):continue
            u=((len(b)-np.searchsorted(np.sort(b),-a,side='right'))/len(b)).mean()
            d=(np.searchsorted(np.sort(b),-a,side='left')/len(b)).mean()
            if len(a)*len(b)<=300:
                assert abs(u-((a[:,None]+b[None,:])>0).mean())<1.e-12
            out.append(dict(mo=mo,pred=forecast,up=u,down=d,mean=(a.mean()+b.mean())/2,n=len(a)*len(b)))
    return pd.DataFrame(out)
def collect(q,src,m,key,h):
    t=q[q.pred>0].set_index('mo')
    v=q[q.pred<0].set_index('mo')
    common=t.index.intersection(v.index)
    r=t.loc[common,'up']-v.loc[common,'up']
    both=pd.concat([t.up,v.down]).groupby(level=0).mean()
    z=dict(market=m,h=h,src=src,signal=key,months=q.mo.nunique(),pos=len(t),neg=len(v),both=len(common),n=q.n.sum(),up=t.up.mean(),down=v.down.mean(),avg_hit=both.mean(),avg_base=q.groupby('mo').up.mean().mean(),meanP=t['mean'].mean(),meanN=v['mean'].mean(),delta=r.mean(),diffret=(t.loc[common,'mean']-v.loc[common,'mean']).mean())
    if len(r)>=24:
        u=boot(len(r),6)@r.to_numpy()/len(r)
        z.update(zip(['lo','hi'],2*r.mean()-np.quantile(u,[.975,.025])))
    return z
def extended(m):
    t00=leggi(m).query("src=='T00'")
    out=[];ds=[];detail=[]
    for src,g in [('T00',t00[t00.slot.notna()]),('ORIG',t00[t00.position>0]),('Inizio',grid(m,'Inizio')),('Mezzo',grid(m,'Mezzo'))]:
        for h in ['M','21'] if src in ['T00','ORIG'] else ['M']:
            x=split(g,h)
            for name in ['D','Dc','I','B','recent','Dfull','Dcfull']:
                if name.endswith('full') and src not in ['T00','ORIG']:continue
                k=name.replace('full','')
                y=x[x.same86] if name.endswith('full') else x
                q=pairs(y,k)
                if q.empty:continue
                out.append(collect(q,src,m,name,h));ds.append(q.assign(src=src,market=m,signal=name,h=h))
                if src=='T00' and h=='M':
                    z=paired(y,k)
                    for _,val in q.iterrows():
                        a,b=z[z.mo==val.mo].itertuples(index=False)
                        prev=np.sign(abs(a.recent)*np.sign(a.recent)*np.sign(a.trend)+b.recent*np.sign(b.trend))
                        later=(a.late+b.late)/2
                        detail.append(dict(market=m,signal=name,mo=val.mo,pred=val.pred,ret=val['mean'],late=later,recent=prev,hit=val.pred*val['mean']>0,hit_recent=prev*val['mean']>0,hit_late=val.pred*later>0,up=val['mean']>0))
    return out,ds,detail
def risk(m,cal):
    a=carica(m);g=grid(m,cal);v=split(g,'M')
    v['vmed']=v.groupby('mo').vol21.transform('median')
    t=v[np.isfinite(v.nextvol)&(v.nextvol>0)&(v.vol21>0)&np.isfinite(v.minimum)].copy()
    output=[]
    for tag in ['close','open']:
        hist=window(a[2],t,63) if tag=='close' else np.diff(np.log(window(a[5],t,64)),axis=1)
        short=hist[:,-21:].std(1);long=hist.std(1)
        if tag=='close':np.testing.assert_allclose(short,t.vol21,atol=1.e-12)
        with np.errstate(divide='ignore',invalid='ignore'):
            log=np.log(t.nextvol/short);lag=np.log(short/long)
        z=t.assign(log=log,volup=t.nextvol>short,lag=lag,loss=t.minimum<-.05)
        z=z[np.isfinite(log)&np.isfinite(lag)]
        # stessi gruppi di E, aggiunta della classe di volatilità breve/lunga
        z=z.copy();z['mo']=z.mo+'_'+(z.lag>0).astype(int).astype(str)
        stats=make(z,2,['volup','log','loss','lag'])
        stats['mo']=stats.mo.str[:7]
        for name,c in stats.groupby('signal'):
            if name not in ['I','B','B_21','D','R21','X21']:continue
            w=c.groupby('mo')[['volup','log','loss','lag']].mean()
            for f in w.columns:
                p=w[f].to_numpy();n=len(p)
                b=boot(n,6)@p/n
                lo,hi=2*p.mean()-np.quantile(b,[.975,.025])
                output.append(dict(market=m,calendar=cal,price=tag,signal=name,metric=f,nm=n,n=c.n.sum(),delta=p.mean(),lo=lo,hi=hi))
    return output
def main():
    stats=[];ds=[];d=[];r=[]
    for m in M:
        a,b,c=extended(m);stats+=a;ds+=b;d+=c
        for cal in ['Inizio','Mezzo']:r+=risk(m,cal)
        print(m,flush=True)
    save(pd.DataFrame(stats),'trasferimento.csv');save(pd.concat(ds,ignore_index=True),'coppie_estese.csv.gz');save(pd.DataFrame(d),'previsioni_comuni.csv')
    save(pd.DataFrame(r),'rischio.csv')
    print(pd.DataFrame(stats).query('h=="M" and signal in ["D","Dc","Dfull","Dcfull"]').round(4).to_string(index=False))
    print(pd.DataFrame(r).query('signal=="B_21" and metric in ["log","volup"]').round(4).to_string(index=False))
if __name__=='__main__':main()
