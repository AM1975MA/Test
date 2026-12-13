"""HF09C. Does 12 x 5 add predictability beyond past returns and the original G?"""
from previsioni09 import *
def relative_history():
    z=pd.read_pickle('tmp/quality.pkl').sort_values(K+['position'])
    rows=[]
    for m,h in z.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            dates=pd.DatetimeIndex(raw['dates'])
            names=pd.Index(raw['names'])
            price=raw['close']
        for r in h.itertuples():
            j=names.get_loc(r.ticker)
            x=price[:dates.searchsorted(r.date),j]
            x=x[np.isfinite(x)&(x>0)][-61:]
            assert len(x)==61
            rows.append(dict(market=m,date=r.date,position=r.position,R60=x[-1]/x[0]-1,G60=r.G60))
    g=pd.DataFrame(rows)
    dif=g.groupby(K)[['R60','G60']].diff()
    extra=g[K].assign(pos=g.position-1,d60=dif.R60,dg60=dif.G60)
    return g[K+['position','R60']],extra[extra.pos>=1]
def attach(d,e):
    d=d.merge(e,on=K+['pos'],validate='1:1')
    d['near_d60']=d.d60*d.close_gap
    d['near_dg60']=d.dg60*d.close_gap
    return d

def measure(x,p,key,targets,ver):
    df=x[x.date.ge(B)].merge(p,on=K+[key],validate='1:1')
    df=df[df.valid].copy()
    s={};rows=[]
    for m,k in df.groupby('market'):
        for target in targets:
            for tag,g in ([('all',k)] if key=='position' else [('all',k),('near',k[k.near])]):
                b=(g['Base_'+target]-g[target])**2
                t=(g['Estesa_'+target]-g[target])**2
                month=g.date.dt.strftime('%Y-%m')
                s[m,target,tag]=(b-t).groupby(month).mean()
                q=g.common
                before=b[q].groupby(month[q]).mean()
                after=t[q].groupby(month[q]).mean()
                rows.append(dict(version=ver,market=m,target=target,scope=tag,n=len(before),loss=after.mean(),
                          baseline=before.mean(),reduction=1-after.mean()/before.mean()))
    return pd.DataFrame(rows),family(s,['market','target','scope'],ver)

def test():
    r,e=relative_history()
    singles=pd.read_pickle('tmp/single.pkl').merge(r,on=K+['position'],validate='1:1')
    pairs_train=attach(pd.read_pickle('tmp/pair.pkl'),e)
    ps,fs=predict(singles,BASE+['R60','G'],['G60'],TF,'position')
    pp,fp=predict(pairs_train,PAIR+['d60','near_d60','dg','near_dg'],['dg60','near_dg60'],TP,'pos')
    save('C_stime_singoli',fs);save('C_stime_coppie',fp)
    save('C_previsioni_singoli',ps,True);save('C_previsioni_coppie',pp,True)
    items=[]
    for ver in ['base','D2']:
        a=read(ver+'_singoli',True).merge(r,on=K+['position'],validate='1:1')
        p=attach(read(ver+'_coppie',True),e)
        for t in (a,p):
            t.drop(columns=[x for x in t if x.startswith(('Estesa_','Base_','Media_'))],inplace=True)
        items.append(measure(a,ps,'position',TF,ver)+measure(p,pp,'pos',TP,ver))
    for k,obj in zip(['C_singoli','C_bande_singoli','C_coppie','C_bande_coppie'],zip(*items)):
        save(k,pd.concat(obj,ignore_index=True))

def compare():
    months=read_months()
    series={}
    for m in M:
        for ctrl in ['UNICA','Momentum','Crescita']:
            series[m,ctrl]=(months[m,'Settimane']-months[m,ctrl])*12
    save('C_conto',family(series,['market','ref'],'base'))
    d=read('base_decisioni_comuni',True)
    z=d.pivot(index=K,columns='arm',values='action').reset_index()
    q=d[d.arm.eq('Settimane')&d.action.ne(0)]
    y=q[K+['from_rank','to_rank','buy_on_day','path_weight','missing64']].merge(z,on=K,validate='1:1')
    om=read('omissioni',True).query('arm=="Settimane" and level=="decisione"')
    om['date']=pd.to_datetime(om.date)
    y=y.merge(om[K+['original','without']],on=K,validate='1:1')
    for ctrl in ['Momentum','Integrata','Insieme','Crescita']:y['same_'+ctrl]=y.Settimane==y[ctrl]
    save('C_cambi',y)
def read_months():
    return pd.read_csv('results/mesi.csv.xz',float_precision='round_trip').query('scenario=="base"').pivot(index='month',columns=['market','arm'],values='log')
if __name__=='__main__':
    test()
    compare()
    manifest()
