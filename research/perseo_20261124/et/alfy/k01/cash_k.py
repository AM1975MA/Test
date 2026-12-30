"""Independent sensitivity, only for the confirmed missing distribution of EPI."""
from common_k import *
import extension_k as ext
from evaluate_k import evaluate
def run():
 ext.confirm()
 ext.P=P/'epi';ext.C=C/'epi';ext.R=R/'epi'
 for path in [ext.P,ext.C,ext.R]:path.mkdir(exist_ok=True,parents=True)
 p=dict(np.load(C/'USA_ext.npz'));d=pd.DatetimeIndex(p['dates'])
 i=d.get_loc('2026-12-09');j=pd.Index(p['names']).get_loc('EPI')
 assert p['clean'][i,j] and p['div'][i,j]==0
 v=1.2122 # WisdomTree, ex 9 Dec, paid 11 Dec. US dollars per share.
 p['div'][i,j]=v;p['ret'][i,j]=(p['close'][i,j]+v)/p['close'][i-1,j]-1
 assert abs(p['ret'][i,j])<.25 and (ext.roll(p['ret'],21,'std')[i:,j]>0).all()
 np.savez_compressed(ext.C/'USA_ext.npz',**p)
 ext.score('USA');ext.labels('USA')
 x=pd.read_parquet(ext.P/'USA_new.parquet')
 y=pd.read_parquet(P/'USA_new.parquet')
 assert x[I+['asset']].equals(y[I+['asset']])
 assert x[x.date<d[i]][['mix_resid','mom63','cluster_id','flex']].equals(y[y.date<d[i]][['mix_resid','mom63','cluster_id','flex']])
 evaluate(pd.concat([x]+[pd.read_parquet(P/'xesc'/f'{m}_new.parquet') for m in ['EU','TR']],ignore_index=True),'corrected')
if __name__=='__main__':run()
