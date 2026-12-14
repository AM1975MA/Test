"""Atlante offline, esempio per ogni serie scelto per data, mai per rendimento."""
from modelli import *
import json,re
def num(x,scale=1):
    return round(float(x)*scale,6) if np.isfinite(x) else None
def build():
    t=pd.read_csv(RES/'strumenti21.csv.gz')
    h=pd.read_csv(RES/'dettaglio.csv.gz',low_memory=False)
    h=h[h.modo=='singolo'].set_index(['market','ticker','h'])
    out=[]
    for m in MK:
        a,ix,X=dati25(m);d,names,cl,op=dati(m)
        f=np.load(DEST/f'{m}_21.npz')['singolo']
        y=a['r21'][ix]
        valid=np.isfinite(f[:,0,0]+y)
        tr=a['prev'][ix]*10+a['state'][ix]
        grp=np.searchsorted(a['j'][ix],np.arange(len(names)+1))
        for j,(ticker,row) in enumerate(t[t.market==m].set_index('ticker').iterrows()):
            assert re.fullmatch(r'[A-Za-z0-9._&^+-]+',ticker) and names[j]==ticker
            rec=[ticker,m,int(row.n),int(row.mesi)]
            u,v=grp[j:j+2]
            k=np.flatnonzero(valid[u:v])+u
            assert len(k)==row.n
            if len(k):
                sel=k[tr[k]==78]
                idx=sel[-1] if len(sel) else k[-1]
                vec=X[ix[idx]]
                snap=[str(d[a['i'][ix[idx]]].date()),int(tr[idx]),len(sel),[num(x) for x in vec[8:17]],
                    *[num(x,100) for x in (a['past'][ix[idx]],f[idx,0,1],f[idx,5,1],y[idx])]]
                def diff(r,co,met):
                    base=r[co[1]+'_'+met]
                    return num(1-r[co[0]+'_'+met]/base,100) if base>0 else None
                scores=[]
                for met in ['Brier','MSE']:
                    items=[]
                    for co in ['GL','DL','VL','AL','KL','GB','GT']:
                        key=co+'_'+met+'_'
                        items.append([diff(row,co,met)]+[num(row[key+z],1000 if met=='Brier' else 10000) for z in ('lo','hi')])
                    scores.append(items)
                rec.extend([snap,scores])
            else:rec.extend([None,None])
            hs=[]
            for tag in ['1','5','10','21','M']:
                r=row if tag=='21' else h.loc[(m,ticker,tag)]
                hs.append([int(r.n),*[diff(r,'GL',met) for met in ['Brier','MSE','Modulo']]])
            rec.append(hs)
            out.append(rec)
        del a,X
    assert len(out)==2083
    data=json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    template=Path('codice/atlante.html').read_text()
    dest=DEST.parent/'Perseo_ET25_Traiettorie.html'
    dest.write_text(template.replace('/*DATA*/',data))
    print(dest,dest.stat().st_size)
if __name__=='__main__':build()
