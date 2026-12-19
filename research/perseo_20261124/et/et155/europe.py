from base import *
a=rd(Z/'decisions.csv').query("m=='EU' and grad>0")
out=[]
with e.data('EU') as h:
    for skip in ['none']+a.date.tolist()+['both']:
        z=h.tape.copy()
        for row in a.itertuples():
            if row.date!=skip and not (skip=='both' and row.date in ('2024-06-03','2024-07-01')):modify(h,z,row,row.grad)
        v=book(h,z)[0].loc['2024':];s=stats(v,'2024')
        if skip=='none':assert np.allclose(v,rd(Z/'nav_EU.csv').grad)
        out.append([skip,s['cagr'],s['dd'],str((v/v.cummax()).idxmin().date())])
f=pd.DataFrame(out,columns=['skip','cagr','dd','trough']);save(f,'europe');print(f)
