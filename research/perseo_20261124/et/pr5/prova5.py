from criteri5 import *
import multiprocessing as mp
def diff(x,z,thr):
    d=x-z;f=d[M13].sum();h=d[~M13].sum()
    return int(x[M22].sum()>0 and x[M47].sum()>thr+1e-10 and f+h>1e-10 and 100*np.expm1(f)>=-2 and (f>=0 or h>=-3*f))
def cut(x,z,m):
    i=np.where(m)[0];j=i[np.argsort((x-z)[i])[:-3]]
    return perf(x[j])-perf(z[j])
def one(m,full):
    e=make_env(area(m));mo=e['mo']
    if full:L=attach(e)
    rows=[];cases=[];choices=[];dates=[];data={}
    if full:data.update(mo=mo,days=e['days'])
    for g in (['FULL'] if full else G[1:]):
        fn,ids,w,z=sim(e,g);B=plans(z)['G6B'];sets,logs=names(e,g,ids,w,z,full)
        if full:
            data.update(sets);data.update(pesi=w,q=B)
            for k,events in logs.items():
                for v in events:
                    cases.append(dict(area=m,mod=k,data=e['days'][v['t']],**v,iniziale=e['meta'].iloc[v['orig']].family,scelta='' if v['alt']<0 else e['meta'].iloc[v['alt']].family))
                keep=[r for r in events if r['alt']>=0]
                choices.append(dict(area=m,mod=k,eventi=len(events),cambi=len(keep),unici=sum(r['admit']==1 for r in keep),altre_scelte=sum(r['alt']!=r['ref'] for r in keep),gruppo=sum(r['classe']==1 for r in keep),affini=sum(r['classe']==.5 for r in keep),altro=sum(r['classe']==0 for r in keep),con_freq=sum(r['storia']>=126 for r in keep),giorni_diff_WB=(sets[k]!=sets['WB']).any(1).sum()))
        ref=load(U/'repliche.npz') if full else None
        for sc in SC:
            dup={}
            for k in TAG:
                if full:L.clear()
                y,o=fn(sc,B,sets[k],audit=True,python=full);x=monthly(y,mo)
                if k=='G6B':base=x
                if k=='WB':wb=x
                if full and sc in ('v2','c2') and k in ('G6B','WB'):verify(y,o,ref[m+sc+k],ref[m+sc+k+'o'])
                if k=='G6B':wb=x
                same=hashlib.sha256(y.tobytes()+o.tobytes()).hexdigest()
                rec=dict(area=m,gruppo=g,sc=sc,mod=k,**metrics(y,mo),**trace(e,y,o),vs_G6B=perf(x-base),vs_WB=perf(x-wb) if k!='G6B' else None,d22=perf(x[M22])-perf(base[M22]),d47=perf(x[M47])-perf(base[M47]),d13_rel=perf((x-base)[M13]),d47_24=perf(x[M47&(months>='2024-01')])-perf(base[M47&(months>='2024-01')]),d47_senza3=cut(x,base,M47),d22_senza3=cut(x,base,M22),supera_WB=diff(x,wb,wb[M47].sum()),criterio_base=diff(x,base,base[M47].sum()),uguale=dup.get(same,''))
                if k=='WB':rows[-1]['vs_WB']=perf(base-wb);rows[-1]['supera_WB']=diff(base,wb,wb[M47].sum())
                dup.setdefault(same,k)
                if full:
                    rec.update(residual(L))
                    for i,t in enumerate(months):dates.append(dict(area=m,mod=k,sc=sc,mese=t,blocco=22 if M22[i] else 13 if M13[i] else 47,r=100*np.expm1(x[i])))
                    if m=='TR' and sc=='v2':(U/'tc'/(k+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
                rows.append(rec)
                data[sc+k]=y;data[sc+k+'o']=o;data[sc+k+'r']=x
        if not full:np.savez_compressed(U/(m+'_'+g+'.npz'),**data);data={}
    if full:np.savez_compressed(U/(m+'_full.npz'),**data)
    print(m,len(rows),flush=True)
    return rows,cases,choices,dates
def main(full):
    with mp.get_context('fork').Pool(3) as pool:
        a=pool.starmap(one,[(m,full) for m in AREAS])
    tab=lambda i:pd.DataFrame(sum([x[i] for x in a],[]))
    df=tab(0)
    if full:
        save5(tab(1),'cambi',True);save5(tab(2),'selezione');save5(tab(3),'mesi',True)
        save5(df,'completi',True)
        for m in AREAS:save5(df[df.area==m],m)
    else:save5(df,'parti',True)
if __name__=='__main__':main(sys.argv[1]=='FULL')
