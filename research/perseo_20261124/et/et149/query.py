"""Recover a daily prediction using previous year state and cumulative replay."""
from online import *
def query(m,date):
    d=inputs(m);day=d['day'];t=list(day).index(date)
    f=np.load(P/(m+'_panel.npz'))['feat']
    a=np.load(P/(m+'_archive.npz'));al=a['alarms']
    _,y,ok=target(d,5)
    s=initial();prior_days=np.flatnonzero(day<date[:4]);first=0
    if len(prior_days):
        first=prior_days[-1]+1
        for k in s:s[k]=a[k+day[first-1][:4]]
    for u in range(max(first,6),t+1):train(s,d,f,y,ok,u-6)
    j=d['rows'][t]
    if not len(j):raise ValueError('Nessuna previsione')
    p=preds(s,d,f,t)
    risk=(d['risk'][t,j,None]&bits)>0
    assert np.array_equal(alert(p[-1],risk),(al[t,j,9,None]&bits)>0)
    i,k=np.nonzero(risk)
    out=pd.DataFrame(dict(m=m,date=date,ticker=d['tick'][j[i]],tag=np.array(tags)[k]))
    for ix,c in enumerate(names):out[c]=p[ix,i,k]
    for ix,c in enumerate(policies):out['alarm_'+c]=(al[t,j[i],ix]&bits[k])>0
    return out
if __name__=='__main__':print(query(sys.argv[1],sys.argv[2]).to_csv(index=False,float_format='%.8g'),end='')
