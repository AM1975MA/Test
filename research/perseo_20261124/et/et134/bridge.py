"""ET134B. Mechanical intermediate order, no new features."""
from lock import *
B=Path('et134/b')
def run():
    a=rd('et132/lock/orders.csv.gz')
    r=rd('et132/b/orders.csv.gz')
    assert np.array_equal(a.row,r.row)
    # use the archived keys to identify month and market
    from freeze import panel
    z=panel()
    h=z[z.ok&z.rep][key+['row']].merge(a,on='row',validate='1:1').merge(r,on='row',validate='1:1')
    out=[]
    for _,g in h.groupby(key):
        v=g[g.R<=10].sort_values('ORIG')
        assert len(v)==10 and v.ORIG.is_unique
        out.append(pd.DataFrame(dict(row=v.row.to_numpy(),I=np.arange(1,11))))
    d=pd.concat(out).sort_values('row')
    assert len(d)==1740 and d.row.is_unique
    save(d,B/'first10.csv')
if __name__=='__main__':run()
