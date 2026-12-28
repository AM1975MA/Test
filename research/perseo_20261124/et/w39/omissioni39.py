"""Rimuove una revisione o un mese di segnali. Le decisioni successive seguono il nuovo inventario."""
from motore39 import *
def single(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    book=options(fore);out=[];hashes=[];diagn=[]
    for tag in ('STATO','SOGLIA20'):
        pl,opt,other,ext=rules(ps,ix,end,alt,book,fixed[tag],mo)
        v,f,lim,er,act,held,path=simulate(m,(pl,opt,other,ext),ix,end,z['keep'])
        table=metric(np.stack([v,base[4],base[0]]),days)
        units={};cache={}
        for i in np.flatnonzero(act):
            d=str(days[ix[i]].date())
            units[('revisione',d)]=[i]
            units.setdefault(('mese',d[:7]),[]).append(i)
        for (level,unit),items in units.items():
            key=tuple(items)
            if key not in cache:
                mod=opt.copy();mod[items]=0
                vx,ff,_,_,ax,hx,_=simulate(m,(pl,mod,other,ext),ix,end,z['keep'])
                i=items[0];k=ix[i]+1
                assert np.array_equal(vx[:k+1],v[:k+1]) and np.array_equal(ff[ff['day']<k],f[f['day']<k])
                assert not ax[items].any()
                later=int((ax!=act).sum())-len(items)
                cache[key]=metric(vx,days),later
                if len(items)==1:
                    c,role=divmod(int(act[i])-1,4);j=pl[0][ix[i],c];r=other[i]
                    until=min(ix[i]+5,ix[i+1] if i+1<len(ix) else end-1)
                    def trades(a,who,side):
                        return int(((a['day']>=k)&(a['day']<=until)&(a['id']==who)&(side*a['qty']>0)).any())
                    def delta(a):
                        u=a[(a['day']>=k)&(a['day']<k+7)]
                        return np.array([u['fee'].sum()/v[k]*1.e4,len(u)])
                    realized=(v[k+7]-vx[k+7])/v[k]*1.e4 if k+7<=end else np.nan
                    cost,num=delta(f)-delta(ff) if k+7<=end else [np.nan,np.nan]
                    isheld=int((held[i]>>c)&1);actual=int(f['qty'][(f['day']<k)&(f['id']==j)].sum()>0)
                    assert isheld==int(f['qty'][(f['day']<k-1)&(f['id']==j)].sum()>0)
                    forecast=fore[4,isheld,i,c,int(role in (1,2))]
                    assert forecast>cfg[fixed[tag],4]
                    diagn.append([m,g,tag,unit,'VECL'[role],isheld,actual,trades(f,j,-1),trades(f,r,1),trades(f,j,1),trades(ff,j,1),
                        forecast,realized,cost,num,later])
            met,later=cache[key]
            row=dict(area=m,gruppo=g,metodo=tag,livello=level,unita=unit,segnali=len(key),altre_modifiche=later)
            for name,value in met.items():
                orig,rel,bp=table[name]
                row.update({name:value,'vsRel_'+name:value-rel,'vsBP_'+name:value-bp,'contributo_'+name:orig-value})
            out.append(row)
        hashes.append([m,g,tag,len(units),len(cache),hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()])
    print(g,m,len(out),len(diagn),flush=True)
    return out,hashes,diagn
def job(pair):
    try:return single(pair)
    except Exception:traceback.print_exc();raise
if __name__=='__main__':
    out,summary,diagn=zip(*batch(job))
    df=pd.DataFrame(sum(out,[]));priv('omissioni',df)
    pd.DataFrame(sum(summary,[]),columns='area gruppo metodo omissioni replay impronta'.split()).to_csv(Q/'controllo_omissioni.csv',index=False)
    dg=pd.DataFrame(sum(diagn,[]),columns='area gruppo metodo data azione detenuto apertura venduto acquistata comprato comprato_senza previsto_pb beneficio_pb spese_pb ordini altre_modifiche'.split())
    priv('interventi',dg)
    salva('omissioni',df[(df.gruppo=='FULL')&(df.metodo=='STATO')])
    r=df.groupby(['area','gruppo','metodo','livello'])
    x=r[['vsRel_Calmar','vsRel_Sortino','vsBP_Calmar','vsBP_Sortino']].min().join(r.size().rename('prove')).reset_index()
    salva('sensibilita',x)
