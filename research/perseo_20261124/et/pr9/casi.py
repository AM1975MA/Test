"""Scenari a parità di calendario o con calendario U109 ricalcolato."""
from scelta import *
import json
def piano(key):
    p=getp()
    if key.startswith('monte'):
        y=pd.read_csv(P/'ridotto.csv',keep_default_na=False).set_index('date')
        p=p[p.date.isin(y.index)|(p.index==0)].reset_index(drop=True)
        assert len(y)+1==len(p) and (y.known.values==p.known.values[1:]).all()
        for i in p.index[1:]:
            a,b=y.loc[p.date[i],['a','b']]
            if a!=p.at[i,'origin_a'] or b!=p.at[i,'origin_b']:
                p.loc[i,'changed']=False
                p.loc[i,['origin_a','a']]=a or np.nan;p.loc[i,['origin_b','b']]=b or np.nan
    if key in ['mensile','rango_mensile']:
        p=p[~p.date.str[:7].duplicated()|(p.index==1)].reset_index(drop=True)
        assert len(p)==83
    if key=='no_F7' or key.endswith('senza') or key.startswith('rango'):
        p['changed']=False
        p[['a','b']]=p[['origin_a','origin_b']].values
    return p
def run(key):
    p=piano(key);b,fn=hist(p);u=labels();keep=np.ones(b.n,bool)
    if key.startswith('monte') or key=='tre':keep[info(u)]=False
    for theme,m,t,s,pat in eventi:
        if key==theme:keep[ids(u,t)]=False
    if key.startswith('rango'):
        # Nessun titolare da salvaguardare. La seconda identità assente non ha una famiglia nell'universo.
        b.fam=np.r_[b.fam,-1,-2];b.lr=np.pad(b.lr,((0,0),(0,2)),constant_values=np.nan)
        for e in b.events:
            e.init=[b.n,b.n+1,b.n,b.n+1]
            e.av=np.r_[e.av,False,False];e.fresh=np.r_[e.fresh,False,False]
        vv=fn(b,np.r_[keep,False,False])
    else:
        if key=='inverso':
            for e in b.events:e.order=e.order[::-1]
        vv=fn(b,keep)
    z=init(b,p,keep)
    # S11 storico a date identiche. Il controllo senza S11 e F7 viene misurato su entrambi i lati.
    src=inspect.getsource(build)
    src=src.replace("tab=s11[s11[:,11]==2];assert len(tab)==z.test.sum()","tab=s11[s11[:,11]==2]; tab=tab[map9]; assert len(tab)==z.test.sum()")
    stamp=getp().date;stamp=stamp[stamp>='2022-01-03']
    ids9=pd.Index(stamp).get_indexer(p.date[z.test])
    assert ids9.min()>=0
    src=src.replace('v=dict(vars(sl),T9=T)','v=dict(vars(sl),T9=T,map9=ids9)')
    if key=='no_S11' or key.endswith('senza'):src=src.replace('flip[z.test]=(tab[:,12]>.5)&(tab[:,13]>0)','flip[z.test]=0')
    v=dict(globals(),ids9=ids9);exec(src,v);z=v['build'](z,vv)
    if key=='no_div':
        v=dict(vars(ct));exec(inspect.getsource(ct.chain).replace('pd.DataFrame(e.L).ffill().values','e.L'),v)
        forms=v['chain'](z)
    else:forms=chain(z)
    j,w,q=forms['G6B'];plan=np.where((w>0)&(q[:,0,None]>0),j,-1)
    assert keep[j[w>0]].all()
    arr=dict(j=j,w=w,q=q,days=z.d.values,mo=z.mo,keep=keep,mode=z.mode,shock=z.shock,cap=z.cap,flip=z.flip,
             D=vv['D'][0],raw=vv['NO_CLUSTER'][0],ix=z.ix,Z=forms['Z'][2])
    if key=='storico':lines(z,forms,np.load(R/'sim13r/TR_piani.npz'))
    for lag in [2,1,0]:
        y,o=ct.verify(z,forms['G6B'],'n'+str(lag))
        assert keep[o['id']].all()
        arr['y'+str(lag)]=y;arr['o'+str(lag)]=o
        if lag==2:(P/'tc'/(key+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),benchmark_sharpe=0,mar=0,periods_per_year=252)))
    np.savez_compressed(P/(key+'.npz'),**arr)
    print(key,len(p)-1,int(p.changed.sum()),int(z.flip.sum()),arr['y2'][-1],flush=True)
cases='storico inverso chip cina_tech blockchain tre monte mensile rango rango_mensile storico_senza monte_senza no_div no_F7 no_S11'.split()
if __name__=='__main__':run(sys.argv[1])
