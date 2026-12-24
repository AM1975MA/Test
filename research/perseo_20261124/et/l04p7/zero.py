"""Exploratory paired epoch-zero diagnostic. All hyperparameters from previously locked file, no reselection."""
from net import *
check('input','data','paths','tree','locked')
def predict(m):
    q=Walk(m);a=dict(np.load('priv7/out_'+m+'.npz'))
    choices=pd.read_csv('p7/choices_'+m+'.csv').query("model=='Net'").set_index('j')
    forecasts=np.full((len(a['s']),29),np.nan)
    for j in range(10,55):
        tr,te,x,b,y,w=q.advance(j)
        if j<21 or not len(te):continue
        row=choices.loc[j];name=row.choice
        train=design(x,name);test=design(b,name)
        def one(seed):
            a=init(name,seed);m=[0]*len(a);v=m.copy()
            before=forward(a,test,name)[0]
            for k in range(int(row.epochs)):
                pred,tape=forward(a,train,name)
                grad=backward(a,tape,w*(pred-y),name)
                for i,g in enumerate(grad):
                    m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
                    a[i]-=row.lr/(1-.9**(k+1))*m[i]/(np.sqrt(v[i]/(1-.999**(k+1)))+1e-8)
            return np.c_[before,forward(a,test,name)[0]]
        out=np.column_stack([.5*(one(s)+one(s+200)) for s in [147]+list(range(900,912))])
        ids=q.row[te];np.testing.assert_allclose(out[:,1],a['prob'][ids,0],atol=1e-12,rtol=0)
        final=np.load('priv7/'+m+'_'+name+'.npz')['pred'][te,lrs.index(row.lr),23]
        sign=np.zeros(len(te))
        for s in [-1,1]:
            sel=q.s[tr]==s;t=q.j[tr[sel]];v=1/np.bincount(t)[t];sign[q.s[te]==s]=(1+v@y[sel])/(2+v.sum())
        forecasts[ids]=np.c_[out,final,sign,a['prob'][ids,5]]
    np.save('priv7/zero_'+m+'.npy',forecasts)
if __name__=='__main__':predict(sys.argv[1])
