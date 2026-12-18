from score146 import *
a=data()
out=[]
for (m,d),v in a.groupby(['market','date']):
    b=v[v.valid&(v.rankR<=20)]
    i,j=np.triu_indices(len(b),1);q=b.q.values;y=b.gain.values
    extreme=b['tail'].values
    for name in ['extreme','all','neither','unrestricted']:
        if name=='extreme':l,h=pairs(b)
        else:
            ok=(y[i]!=y[j])
            if name!='unrestricted':ok&=abs(q[i]-q[j])<=.05
            if name=='neither':ok&=~(extreme[i]|extreme[j])
            l,h=i[ok],j[ok]
            l,h=np.where(y[l]>y[h],l,h),np.where(y[l]>y[h],h,l)
        row=dict(m=m,date=d,scope=name,n=len(l))
        for c in ['D','omega','P','sign','omit_jerk','omit_o4']:
            row[c]=mean(hit(b[c].values,l,h))
            if name=='unrestricted' and len(b)>1:row['rho_'+c]=spearmanr(b[c],b.gain).statistic
        out.append(row)
t=pd.DataFrame(out)
save(t,'sensitivity')
print(t[t.m=='USA'].groupby(['scope',t.date.str[:4]])[['D','omega','P']].mean().round(4))
print(t[t.m=='USA'].groupby('scope').agg({'n':'sum','D':['count','mean'],'omega':'mean','P':'mean','rho_omega':'mean'}).round(5).to_string())
