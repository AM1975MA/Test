import sys
sys.path.insert(0,'et137')
from lock import *
D=Path('et138')
key=['market','date']
scores=['P','N','O','E','R','I','VOL']
def freeze():
    f=read('forecast')
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    f.loc[f.ok,'N']=b[:,3]
    p=pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(Path('et131/lock').glob('prob*.csv.gz'))]).set_index('row')
    assert p.index.is_unique
    q=pd.read_csv('et137/pairs.csv')
    a=f.loc[q.sel].reset_index(names='row')
    assert a[key].equals(q[key]) and (a.ok&a.rep).all()
    assert np.allclose(a.p+a.down,q.rs) and not a.duplicated(key+['family_id']).any()
    a['R']=-q.R;a['I']=-q.I;a['VOL']=-a.rep_vol
    a['O']=a.sign;a['P']=p.loc[a.row,'P'].values
    assert np.allclose(p.loc[a.row,'H'],1/(1+np.sqrt((1-a.N)/a.N)))
    a['rank']=q.R
    pos=pd.read_csv('et137/c/positions.csv')
    a=a.merge(pos.drop(columns='selected'),on=key+['rank'],validate='1:1')
    sel=pd.read_csv('et130/lock/scelte.csv').query("layer=='L04'")
    assert (sel['last'].fillna('')<sel.cut).all() and (sel.cut<=sel.date).all()
    a=a.merge(sel,on=key,validate='m:1')
    a['E']=np.select([a.selected==v for v in ['N','O','N0','O0','neutral']],[a.N,a.O,.5*a.N+.25,.5*a.O+.25,.5],default=np.nan)
    assert len(a)==1740 and a[scores[:4]].ge(0).all().all() and a[scores[:4]].le(1).all().all()
    a[key+['row','cell','alternatives','selected']+scores].to_csv(D/'locked.csv',index=False)
if __name__=='__main__':freeze()
