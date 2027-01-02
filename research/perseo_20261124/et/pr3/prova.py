from motore import *
import multiprocessing as mp
ALT=['RQ','F','G9','K','RQK','FK']
ALL=['G6B']+ALT+['pRQ','pF']
def score(x,z):
    d=x-z;f=d[M13].sum();h=d[~M13].sum()
    core=x[M22].sum()>0 and d[M47].sum()>1e-10 and f+h>1e-10 and (f>=0 or h>=-3*f)
    i=np.where(M22)[0];keep=i[np.argsort(d[i])[:-3]]
    return dict(pos22=(x[M22]>0).sum(),pos47=(x[M47]>0).sum(),n22_piu=(d[M22]>1e-10).sum(),
        n22_meno=(d[M22]<-1e-10).sum(),d22_senza3=perf(x[keep])-perf(z[keep]),r22_senza3=perf(x[keep]),
        r69=perf(x[~M13]),log69=h*100,log13=f*100,
        **{'passa'+str(b):int(core and 100*np.expm1(f)>=-b) for b in (1,2,3,5)})
def case(m,full):
    e=area(m);mo=e['mo']
    assert np.array_equal(e['days'][mo[:-1]].astype('datetime64[M]').astype(str),months)
    rows=[];dates=[];data={}
    for g in (['FULL'] if full else G[1:]):
        fn,t,a,q,B=prepare(e,g,fac[0]);fk=prepare(e,g,fac[1])[0]
        if full:data.update(mo=mo,days=e['days'],B=B)
        for sc in SC:
            dup={}
            for k in ALL:
                label=k.strip('K').lstrip('p')
                signal=t.get(label,t['Z'])
                if k.startswith('p'):signal=np.r_[False,signal[:-1]]
                y,o,c,err=(fk if k.endswith('K') else fn)(sc,signal,py=full)
                x=monthly(y,mo)
                if k=='G6B':base=y;z=x
                rec=summary(e,sc,g,k,y,o,base)
                for col in ['congiunto','strettamente']:rec.pop(col)
                ix=np.flatnonzero([c[u:v,2:].any() for u,v in zip(a['h'],a['end'])])
                hd=hashlib.sha256(y.tobytes()+o.tobytes()).hexdigest()
                rec.update(**score(x,z),segnali=signal.sum(),attuati=len(ix),uguale=dup.get(hd,''),errore=err)
                dup.setdefault(hd,k)
                rows.append(rec)
                data[g+sc+k]=x
                if not full:
                    data[g+sc+k+'y']=y
                    data[g+sc+k+'o']=o
                    data[g+sc+k+'i']=ix
                if full:
                    data[sc+k]=y;data[sc+k+'o']=o;data[sc+k+'i']=ix
                    if m=='TR' and sc.startswith('c') and k in ALL[:7]:
                        (PR/'tc'/(sc+k+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
                    for i,(u,v) in enumerate(zip(x,z)):
                        dates.append(dict(area=m,sc=sc,mod=k,mese=months[i],blocco=13 if M13[i] else 22 if M22[i] else 47,rendimento=100*np.expm1(u),delta_pp=100*(np.exp(u)-np.exp(v)),delta_log_pb=1e4*(u-v)))
    np.savez_compressed(D/(m+('_full' if full else '_met')+'.npz'),**data)
    print(m,len(rows),flush=True)
    return rows,dates
def main(full):
    global fac
    fac=[factory(False),factory(True)]
    with mp.get_context('fork').Pool(3) as pool:
        a=pool.starmap(case,[(m,full) for m in AREAS])
    rows=pd.DataFrame(sum([x[0] for x in a],[]))
    if full:
        csv(sum([x[1] for x in a],[]),'mesi',True)
        csv(rows,'completi',True)
        csv(rows.query("area=='TR'"),'TR')
        csv(rows.query("area!='TR'"),'estero')
    else:csv(rows,'parti',True)
if __name__=='__main__':main(sys.argv[1]=='FULL')
