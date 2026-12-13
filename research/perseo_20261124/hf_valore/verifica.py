"""Cross-check every component replacement on the same eligible dates and hash exports."""
from valore import *
from publish import manifest

def read(name,n=None):
    f=pd.read_csv('results/'+name+'.csv',float_precision='round_trip')
    if n is not None:assert len(f)==n,name
    return f

def main():
    fit=read('fit',54)
    assert (fit.latest<fit.cut).all() and fit.fallbacks.sum()==0
    assert read('prefissi',16).err.max()<1.e-12
    assert read('conto_prefissi',126).error.max()<1.e-12
    assert read('conto_replica_HF04',45).identical.all()
    assert read('conto_parita',24)[['nav_error','fill_error']].max().max()<1.e-7
    a=read('conto_riconciliazione',96)
    assert a[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
    assert a.max_positions.max()<=2 and a.min_cash.min()>-1.e-7
    for name,n in dict(principale=42,bande=504,conto_confronti=51,conto_bande=459,conto_omissioni=339,
                       conto_marginali=18,B_combinazioni=192,B_incroci=24,B_log_date=53).items():read(name,n)
    assert read('conto_segnali',1044).target_changed.sum()==339
    data=read('decisioni',156).set_index(K).sort_index()
    cross=read('B_incroci_date',1248)
    signals=cross.pivot(index=K,columns='mask',values='signal').rename(columns={0:'vol',1:'prob_only',6:'size_only',7:'mix'})
    out=data[['eligible']].join(signals[['vol','prob_only','size_only','mix']],validate='1:1')
    assert out.notna().all().all() and out.eligible.sum()==149
    for arm in ['vol','mix']:
        assert out[arm].equals(data['pari_'+arm])
    assert not out.loc[~out.eligible].any().any()
    out['changed']=out.mix!=out.vol
    out['prob_changes']=out.prob_only!=out.vol
    out['sizes_match']=out.size_only==out.mix
    assert out.groupby('market').changed.sum().eq(6).all() and not out.prob_changes.any()
    assert out.index[~out.sizes_match].tolist()==[('EU','2025-06-02')]
    save(out.reset_index(),'attribuzione_segnali',False)
    x=read('C_conti',150)
    assert x[['error_nav','engine','error_HF05','error_D2_nav','error_D2_fills']].max().max()<5.1e-7
    assert x.error_D2_nav.count()==12 and x.error_HF05.count()==48
    assert not x.duplicated(['market','arm','version','scenario']).any()
    assert x.query('arm=="pari_mix" and version=="original" and scenario=="base"').shape[0]==3
    manifest()
if __name__=='__main__':main()
