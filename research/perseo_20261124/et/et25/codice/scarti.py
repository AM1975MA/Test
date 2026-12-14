"""Traccia del passaggio dal primo calcolo alla proiezione a precisione estesa."""
from modelli import *
def main():
    before=Path(sys.argv[4])
    rows=[]
    for m in MK:
        for h in HOR:
            name=f'{m}_{h}.npz'
            with np.load(before/name) as old,np.load(DEST/name) as new:
                for k in ['train','endtr','comune','train_pool']:np.testing.assert_equal(old[k],new[k])
                a,b=old['singolo'],new['singolo']
                sel=np.flatnonzero(np.any(np.nan_to_num(a)!=np.nan_to_num(b),axis=(1,2)))
                if len(sel):np.savez(Path('iniziale')/name,indici=sel,singolo=a[sel])
                rows.append([m,h,len(sel),*np.nanmax(abs(a-b),axis=(0,1))])
                b[sel]=a[sel]
                np.testing.assert_equal(a,b)
    salva(pd.DataFrame(rows,columns='market h righe_diverse max_p max_r max_abs'.split()),'scarti.csv')
if __name__=='__main__':main()
