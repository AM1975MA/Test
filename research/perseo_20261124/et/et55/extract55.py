"""Recreate M4/M5 origins. Only the EU candidate set changes."""
from u55 import *
import pickle,hashlib
sys.path[:0]=[str(R/'project/u92'),str(DEP/'M5')]
import build as b
orig=b.metadata
def extract(key):
    m='EU' if key.isdigit() else key
    n=int(key)-159 if key.isdigit() else 0
    root=W/key
    loc=root/'m2_work/corrette';loc.mkdir(exist_ok=True,parents=True)
    file=loc/(m+'.npz');src=R/'corrette'/file.name
    assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==b.BAR_HASH[m]
    b.ROOT=root
    if n:
        meta=catalog().iloc[:n];met=pd.concat([orig(m),meta[['family','isin']]])
        b.metadata=lambda x:met
        a=np.load(src);z=np.load(src.with_name('TR.npz'));ed=pd.DatetimeIndex(a['dates']);td=pd.DatetimeIndex(z['dates'])
        cols=pd.Index(z['names']).get_indexer(meta['isin']);assert cols.min()>=0
        data=dict(dates=a['dates'],names=np.concatenate([a['names'],np.array(ADD[:n])]))
        for field in ['open','high','low','close','volume']:
            v=pd.DataFrame(z[field][:,cols],index=td).reindex(ed).values
            v[ed.to_numpy()[:,None]<pd.to_datetime(meta.listing_first_date).to_numpy()[None,:]]=np.nan
            data[field]=np.column_stack([a[field],v])
        np.savez(file,**data)
    elif not file.exists():file.symlink_to(src)
    z=b.extract(m,b.END)
    if not n:
        old=pd.read_pickle(DEP/'M5/results'/f'eval_{m}_full.pkl')
        pd.testing.assert_frame_equal(z[1],old,atol=1.e-10,rtol=1.e-10)
    if key=='191':
        # Re-extract from physically truncated histories and compare information at decision time.
        t=b.extract(m,b.CUT)
        a=z[1];cols=b.K+['known','family']+b.C
        pd.testing.assert_frame_equal(a.loc[a.date<=b.CUT,cols].reset_index(drop=True),t[1][cols],atol=1.e-10,rtol=0.)
        x=z[0];pd.testing.assert_frame_equal(x[x.maturity<=b.CUT].reset_index(drop=True),t[0],atol=1.e-10,rtol=0.)
    with (root/'origin.pkl').open('wb') as f:pickle.dump(z,f,protocol=5)
if __name__=='__main__':extract(sys.argv[1])
