"""G7E. Confronti per richiesta. Rendimenti ipotetici dell'unità prima dei costi."""
from prezzi import *
from capienza import change,inspect,subprocess
def prepare():
    s=Path('g3/rapido.cpp').read_text()
    s=change(s,'for(int k=0;k<n;k++){','int nx=0;for(int k=0;k<n;k++){')
    s=change(s,'if(want>0){','''if(want>0){
        if(qty.count(j)){
            assert(nx<16*n);double *a=countlog+1+4*nx++;
            a[0]=k;a[1]=j;a[2]=qty[j];a[3]=old;
        }''')
    s=change(s,'countlog[k]=pos.size();','countlog[0]=nx;')
    (P7/'prima.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g7priv/prima.cpp -o g7priv/prima.so'.split(),check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'","P7/'prima.so'")
    s=change(s,'cnt=np.zeros(n)','cnt=np.zeros(n*16*4+1)')
    s=change(s,'return y,out,cnt','return y,out,cnt[1:1+4*int(cnt[0])].reshape(-1,4).astype(int).T')
    d=globals().copy();exec(s,d);return d['compiled']
def audit(e,data,raw):
    c,_,ok,_=raw;op=e['op'];idx=int(e['bm']);dv=e['div'];mo=e['mo']
    y,o,(k,j,q,old)=data;N=op.shape[1];r=k*N+j
    assert (q>0).all() and len(np.unique(r))==len(r)
    def mapqty(z):
        u=o[z];l=u['day'].astype(int)*N+u['id'].astype(int)
        pos=np.searchsorted(np.sort(r),l)
        ix=r.argsort()[pos];assert np.array_equal(r[ix],l)
        return np.bincount(ix,weights=u['qty'],minlength=len(r))
    buys=mapqty(o['qty']>0)
    # Utilizzare soltanto gli stop riferiti ad acquisti della stessa seduta e dello stesso ETF.
    both=np.isin(o['day'].astype(int)*N+o['id'].astype(int),r)
    held=np.maximum(0,buys+mapqty((o['stop']==1)&both))
    gap=(op[k,j]>1.02*e['pc'][k,j]);lim=np.floor(.10*np.minimum(e['med'][k,j],e['vol'][k,j]))
    pred=np.where(e['ok'][k,j]&~gap&np.isfinite(lim)&(lim>0),np.minimum(q,lim),0)
    np.testing.assert_array_equal(pred,buys)
    def rel(d):
        return np.array([c[k,d]/op[k,d]-1,(op[k+1,d]+dv[k+1,d])/c[k,d]-1,(op[k+1,d]+dv[k+1,d])/op[k,d]-1]).T
    with np.errstate(divide='ignore',invalid='ignore'):ret=1e4*(rel(j)-rel(idx))
    eligible=(j!=idx)
    good=eligible & ok[k,j]&ok[k+1,j]&ok[k,idx]&ok[k+1,idx]
    assert np.isfinite(ret[good]).all()
    return dict(k=k,j=j,q=q,old=old,buy=buys,held=held,excess=ret,gap=gap,cap=q>.01*e['med'][k,j],eligible=eligible,valid=good)
def analyze(e,g,sc,tag,x,agg,pairs,matrix):
    mo=e['mo'];n=mo[-1];m=e['m'];full=g=='FULL';k=x['k'];good=x['valid'];cap=x['cap'];buy=x['buy'];rel=x['excess'];gap=x['gap']
    base=dict(area=m,gruppo=g,scenario=sc,modello=tag);flags=dict(tutte=good,eseguite=buy>0,tenute=x['held']>0,oltre_limite=gap,volume=(~gap)&(buy<x['q']),nuove=x['old']==0,aumenti=x['old']>0,sopra=cap,entro=~cap)
    def daily(mask,v):
        h=np.bincount(k[mask],minlength=n);a=np.bincount(k[mask],weights=v[mask],minlength=n)
        return h>0,a/np.maximum(h,1)
    def paired(name,sel,vec):
        val=vec[sel];tmp=np.where(sel,vec,0)
        if full:matrix[m,sc,tag+'_'+name]=np.add.reduceat(tmp,mo[:-1])
        for p in (['intero','ord22','forti','altri69','triennio'] if full else ['intero']):
            u=vec[sel&daymask(e,p)];tail=np.sort(u[u>0])[-3:].sum()
            pairs.append(dict(**base,periodo=p,test=name,date=len(u),pb_somma=u.sum(),pb_media=u.mean() if len(u) else np.nan,senza3_somma=u.sum()-tail))
    for label,flag in flags.items():
        valid=good&flag
        for period in (['intero','ord22','forti','altri69','triennio'] if full else ['intero','ord22','forti']):
            v=valid&daymask(e,period)[k];z=rel[v]
            eligible=(x['eligible']&daymask(e,period)[k]&(flag if label!='tutte' else True)).sum()
            day,night,combined=z.mean(0) if len(z) else (np.nan,)*3
            agg.append(dict(**base,periodo=period,campione=label,richieste=eligible,valide=len(z),giorni=len(np.unique(k[v])),giorno_pb=day,notte_pb=night,intervallo_pb=combined,meno30=combined-30))
    for label,portion in [('eseguite',buy/x['q']-1),('tenute',x['held']/x['q']-1),('gap',-1.*gap),('volume',(buy/x['q']-1)*(~gap))]:
        for t,idx in [('apertura',2),('giorno',0)]:
            paired(label+'_'+t,*daily(good,portion*rel[:,idx]))
    for label,cat in [('sopra_entro',cap),('nuove_aumenti',x['old']==0)]:
        for t,idx in [('apertura',2),('giorno',0)]:
            a,u=daily(good&cat,rel[:,idx]);b,v=daily(good&~cat,rel[:,idx]);paired(label+'_'+t,a&b,u-v)
def sources(e):
    m=e['m'];res=[]
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(e['days']);op=raw['open'][k]
    for sc in ['c1','c2']:
        for tag in ['Z','I150','B']:
            a=load(P7/f'{m}_{sc}_{tag}_segmenti.npz');j=a['nomi']
            with np.errstate(divide='ignore',invalid='ignore'):alt=op[1:,j]/op[:-1,j]-1
            r=e['op'][1:,j]/e['op'][:-1,j]-1;valid=(a['esposto']>0)&np.isfinite(alt)&a['valido']
            diff=abs(alt-r)
            for p in ['intero','triennio','ord22','forti','altri69']:
                dm=daymask(e,p)[:,None];u=valid&dm;w=a['esposto']
                for th in [1,10]:
                    faulty=u&(diff*1e4>th)
                    res.append(dict(area=m,scenario=sc,modello=tag,periodo=p,soglia_pb=th,esposizioni=((w>0)&dm).sum(),riscontrate=u.sum(),diverse=faulty.sum(),capitale_diverso_pct=100*w[faulty].sum()/w[dm[:,0]].sum(),contributo_prezzo_log=(a['giorno']+a['notte'])[faulty].sum(),delta_aritm_pp=100*np.sum(w[u]*(alt[u]-r[u])),delta_assoluto_pp=100*np.sum(w[u]*diff[u])))
    out(res,'fonti_TR')
def main():
    agg=[];pairs=[];matrix={};factory=prepare();start=time.time()
    for m in AREAS:
        e=area(m);raw=rawbars(e)
        if m=='TR':sources(e)
        for g in G:
            obj=read(m,g);ref=load(P7/f'{m}_{g}_libro.npz');fast=factory(e,g)[0];inp=getclosurevars(fast).nonlocals['inp']
            for sc in ['c1','c2']:
                for tag in ['Z','I150','B']:
                    tok=sc+tag;j,w,q=obj[tag];inp[13]=np.ascontiguousarray(j,'i');inp[14]=np.ascontiguousarray(w,float)
                    data=fast(sc,q);verify(*data[:2],ref[tok],ref[tok+'o'])
                    x=audit(e,data,raw)
                    if g=='FULL':np.savez_compressed(P7/f'{m}_{tok}_ordini.npz',**x)
                    analyze(e,g,sc,tag,x,agg,pairs,matrix)
            if g in ['FULL','15B']:print(m,g,round(time.time()-start,1),flush=True)
    a=out(agg,'ingressi_tutti',True);d=out(pairs,'abbinati_tutti',True)
    out(a[(a.gruppo=='FULL')&((a.periodo=='intero')|((a.area=='TR')&a.periodo.isin(['ord22','forti'])))],'ingressi')
    out(d[(d.gruppo=='FULL')&d.test.str.endswith('_apertura')&(d.periodo=='intero')],'abbinati')
    out(d[(d.gruppo!='FULL')&d.test.str.endswith('_apertura')].groupby(['area','scenario','modello','test'],as_index=False).agg(positive=('pb_media',lambda z:(z>0).sum()),negative=('pb_media',lambda z:(z<0).sum()),metacondate=('pb_media','count'),date_med=('date','median'),pb_med=('pb_media','median')),'abbinati_meta')
    confidence(matrix,'bande_ordini')
if __name__=='__main__':main()
