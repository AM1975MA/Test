from fit import *
from scipy.stats import rankdata
def auc(y,x):
    y=np.asarray(y,bool);k=y.sum()
    return (rankdata(x)[y].sum()-k*(k+1)/2)/(k*(len(y)-k)) if 0<k<len(y) else np.nan
def rho(y,x):
    if len(y)>1 and np.ptp(np.asarray(y)) and np.ptp(np.asarray(x)):
        return np.corrcoef(rankdata(x),rankdata(y))[0,1]
    return np.nan
def avg(x):return np.mean(x) if len(x) else np.nan
def measures(g):
    e=g[g['tail']];a={}
    for k,z,t,cols in [('A',g,'tail','A q base_A'),('B',e,'up','B P sign base_B'),('up',g,'up','AB p'),('dn',g,'dn','fall down'),('pos',g,'pos','win base_win')]:
        for c in cols.split():
            a[k+'_'+c+'_auc']=auc(z[t],z[c])
            a[k+'_'+c+'_bs']=avg((z[t].astype(float)-z[c])**2)
    for k,z,t,cols in [('C',g,'pct','C mid r_pct'),('plus',g[g.pos],'gain','plus base_plus'),('minus',g[g.neg],'loss','minus base_minus'),('D',g,'gain','D base_D')]:
        for c in cols.split():a[k+'_'+c+'_mae']=avg(abs(z[t]-z[c]))
    for c in ['C','D','r_pct','AB']:a[c+'_rho']=rho(g.gain,g[c])
    return a
def buckets(v):
    yield 'all',v
    i=0
    for j in [1,2,5,10,20,50]:
        yield 'top'+str(j),v.iloc[:j]
        yield str(i+1)+'-'+str(j),v.iloc[i:j]
        i=j
    yield '51+',v.iloc[50:]
def data():
    f=build()
    b=pd.read_csv('et144/pred.csv.gz',float_precision='round_trip')
    assert set(b.row)==set(f[f.date>='2024'].row)
    return b.join(f[['gain','pct','valid','up','dn','tail','pos','neg','loss','ticker']],on='row',validate='1:1')
def save(x,n):
    x.to_csv('et144/'+n+'.csv',index=False,float_format='%.10g')
if __name__=='__main__':
    a=data();rows=[];main=[]
    for (m,d),v in a.groupby(['market','date']):
        v=v.copy()
        v['mid']=.5
        v['r_pct']=1-(v.rankR.rank()-.5)/len(v)
        g=v[v.valid]
        full=v.nsmallest(50,'rankR').valid.all()
        main.append(dict(m=m,date=d,N=len(v),n=len(g),ext=g['tail'].sum(),full50=full,**measures(g)))
        for c in ['rankR','AB','C','D']:
            u=v.sort_values([c,'row'],ascending=[c=='rankR',True])
            for k,b in buckets(u):
                h=b[b.valid];e=h[h['tail']]
                rows.append(dict(m=m,date=d,order=c,k=k,full50=full,N=len(b),n=len(h),ext=len(e),tailrate=avg(h['tail']),up=avg(h.up),dn=avg(h.dn),balance=avg(h.up)-avg(h.dn),pct=avg(h.pct),ret=avg(h.gain),excess=avg(h.gain)-avg(g.gain),A=auc(h['tail'],h.A),B=auc(e.up,e.B),AB=auc(h.up,h.AB),p=auc(h.up,h.p),P=auc(e.up,e.P),rho=rho(h.gain,-h[c] if c=='rankR' else h[c]),C_rho=rho(h.gain,h.C),D_rho=rho(h.gain,h.D)))
    z=pd.DataFrame(rows);t=pd.DataFrame(main)
    save(t,'monthly')
    for c,h in z.groupby('order'):save(h,'monthly_'+c)
    save(t.groupby('m').mean(numeric_only=True).reset_index(),'global')
    for filt,n in [(z,'positions'),(z[z.full50],'complete')]:
        h=filt.groupby(['m','order','k'],sort=False)
        out=h.mean(numeric_only=True).drop(columns=['N','n','ext','full50']).join(h[['N','n','ext']].sum()).join(h[['pct','A','B','rho']].count().add_suffix('_months'))
        save(out.reset_index(),n)
