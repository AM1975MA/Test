from sensibilita import *
def job(data):
    m,r,code,extra,acts=data
    z=S.dati(m);k=T.rangeidx(z)
    t,d=make(m,r,acts,half=(code=='PARI'))
    x=S.sim(m,r,'base',t,d)
    orig=np.load(navfile(m,r,'base'))
    assert abs(x.nav[:k[2]+1]-orig[:k[2]+1]).max()<1.e-7
    years=(z.days[-1]-z.days[k[2]]).days/365.2425
    def cg(y):return (y[-1]/y[k[2]])**(1/years)-1
    base=cg(orig)
    stats=T.segment(x,k[2],k[-1])
    v=x.nav[k[2]:]
    info=dict(market=m,ref=r,code=code,exclusion=extra,ex_post=code.startswith('FUTURO'))
    row=dict(**info,n=len(acts),base=base,delta=stats['cagr']-base,**stats)
    tr=trades(x);tr=tr[tr.date>=z.days[k[2]]].assign(**info)
    hist=pd.DataFrame(dict(date=z.days[k[2]:],nav=v,**info))
    return row,tr,hist
def main():
    check('congelato.sha256');check('bloccato_F.sha256')
    a=db();s=inp('scelte_sensibilita.csv')
    jobs=[]
    for m in MARK:
        q=a[(a.market==m)&a.test]
        h=q[q.C]
        for pair in h.pair.unique():
            for r in REF:
                jobs.append((m,r,'OMESSA',pair,h[h.pair!=pair].i.tolist()))
        for code in ['PAIR','QUARTER']:
            b=s[(s.market==m)&(s.variant==code)]
            jobs.append((m,E,code,'',b[b.action].i.tolist()))
        jobs.extend([(m,E,'FUTURO_PREZZO','',q[q.spread>1.e-12].i.tolist()),
                     (m,E,'FUTURO_NETTO','',q[q.gain>1.e-12].i.tolist()),
                     (m,E,'SEMPRE','',q.i.tolist()),(m,E,'PARI','',q.i.tolist())])
    res=pool(job,jobs)
    z=pd.DataFrame([x[0] for x in res])
    for a,suffix in [(True,'futuro'),(False,'diagnosi')]:
        table=z[z.ex_post==a]
        save(table,suffix+'.csv')
        save(pd.concat([res[i][1] for i in table.index],ignore_index=True),'ordini_'+suffix+'.csv.gz')
        save(pd.concat([res[i][2] for i in table.index],ignore_index=True),'nav_'+suffix+'.csv.gz')
    print(z[z.ref==E][['market','code','exclusion','n','cagr','delta','mdd']].round(5).to_string(index=False))
if __name__=='__main__':main()
