from common import *
from math import floor
sys.path.insert(0,'data/fonte/x1')
from criteri import S
def check_mcp():
    total=0
    for i in range(1,7):
        n='tc0'+str(i);t=pd.read_csv(R/f'{n}_audit.csv').set_index('id')
        files=json.loads((P/f'{n}_map.json').read_text());a=json.loads((P/f'{n}_out.json').read_text())
        assert len(t)==len(files)==len(a)
        for k,f in files.items():
            assert t.loc[k,'sha256']==hashlib.sha256(Path(f).read_bytes()).hexdigest()
            assert a[k]['_method']['release']==t.loc[k,'release'] and 'error' not in a[k]
        total+=len(t)
    return total
def check_book(m,e):
    errs=[];orders=0
    with np.load(P/f'tc06_{m}.npz') as book:
        for key in book.files:
            if not key.endswith('_ordini'):continue
            y=book[key[:-7]];o=book[key];orders+=len(o)
            k=o['day'].astype(int);j=o['id'].astype(int);n=len(y)
            cols,col=np.unique(j,return_inverse=True)
            pos=np.zeros((n,len(cols)))
            np.add.at(pos,(k+1,col),o['qty']);pos=pos.cumsum(0);assert pos.min()>=0
            cf=np.bincount(k,weights=o['price']*o['qty']+o['fee'],minlength=n)
            cash=10000-np.r_[0,cf.cumsum()[:-1]];assert cash.min()>-1.e-6
            val=cash+(pos*e['op'][:,cols]).sum(1)+(pos*e['div'][:,cols]).sum(1).cumsum()
            errs.append(abs(y-val).max())
    assert len(errs)==24 and max(errs)<1e-5
    return orders,max(errs)
def case(e,a,j,sc):
    lag,frac,bp,_=S[sc];rate=bp/1e4
    k=a+lag
    def cap(i):
        if not e['ok'][i,j]:return 0
        amount=frac*min(e['med'][i,j],e['vol'][i,j])
        return floor(amount) if np.isfinite(amount) and amount>0 and np.isfinite(e['vol'][i,j]) else 0
    limit=e['pc'][k,j]*1.02;price=e['op'][k,j]
    if not limit>0 or not price<=limit:return 0.
    q=min(floor(9999/(limit*(1+rate))),cap(k))
    if not q:return 0.
    cash=9999-q*price*(1+rate)
    for i in range(k+1,k+26):
        cash+=q*e['div'][i,j]
        if i<k+21:continue
        sale=min(q,cap(i))
        if sale:
            cash+=sale*e['op'][i,j]*(1-rate)-1
            q-=sale
        if not q:break
    return cash-10000+(q*e['op'][k+25,j] if q else 0.)
def sensitivity(d,mode):
    g=d.groupby('data');den=g.size()
    c=d[d.C<=3].groupby('data').pb.mean();gm=g.pb.mean()
    overlap=d[(d.M<=3)&(d.C<=3)].groupby('data').size().reindex(den.index,fill_value=0)
    if mode=='trimestre':
        out=[(c-gm)[c.index.to_period('Q')!=q].mean() for q in c.index.to_period('Q').unique()]
    else:
        vals=d.pivot(index='data',columns='j',values='pb')
        first=d[d.C<=3].pivot(index='data',columns='j',values='pb').reindex_like(vals)
        fourth=d[d.C==4].set_index('data').pb.reindex(den.index)
        new_g=(gm.values[:,None]*den.values[:,None]-vals.fillna(0).values)/(den.values[:,None]-vals.notna().values)
        new_c=c.values[:,None]+np.where(first.notna().values,(fourth.values[:,None]-first.values)/3,0)
        out=np.nanmean(np.where(den.values[:,None]-vals.notna().values>=3,new_c-new_g,np.nan),axis=0)
    return dict(esclusione=mode,N=len(d.data.unique()),tre=int((den==3).sum()),comuni=overlap.mean(),identici=(overlap==3).sum(),
                base=(c-gm).mean(),prove=len(out),min_pb=min(out),max_pb=max(out),positive=int((np.array(out)>0).sum()))
def run():
    audit=[];diag=[];stats=check_mcp()
    frame=pd.read_parquet(P/'tc08.parquet')
    for m in areas:
        with np.load(f'data/sim8/{m}_mercato.npz') as z:e={k:z[k] for k in ('days','op','pc','ok','vol','med','div')}
        cal=pd.DatetimeIndex(e['days']);fills,err=check_book(m,e)
        d=frame[frame.area==m].copy();d['t']=cal.get_indexer(d.data)
        assert d.t.min()>=0 and not d.duplicated(['data','scenario','j']).any()
        delta=np.array([case(e,a,j,s)-x for a,j,s,x in d[['t','j','scenario','pb']].itertuples(index=False,name=None)])
        assert np.max(abs(delta))<1e-6
        audit.append(dict(area=m,ordini=fills,conti=24,err_conto=err,casi=len(d),err_operazione=max(abs(delta))))
        for mode in ['ETF','trimestre']:diag.append(dict(area=m,**sensitivity(d[d.scenario=='c1'],mode)))
    write(audit,'tc08v_audit');write(diag,'tc08v')
    print(stats,pd.DataFrame(audit).to_string(index=False),pd.DataFrame(diag).round(3).to_string(index=False),sep='\n')
if __name__=='__main__':run()
