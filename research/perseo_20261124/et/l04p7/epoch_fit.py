"""L04P7-E. Matched paths at fixed previously selected architecture and learning rate."""
from net import *
def compute(m,seed):
    walk=Walk(m)
    recipes=pd.read_csv('p7/choices_'+m+'.csv').query("model=='Net'").set_index('j')
    preds=np.full((len(walk.j),25),np.nan)
    train=np.full((55,25),np.nan)
    for j in range(21,55):
        tr,te,x,b,y,w=walk.advance(j)
        if not len(te):continue
        row=recipes.loc[j];name=row.choice
        A=design(x,name);B=design(b,name)
        def runone(s):
            start=forward(init(name,s),B,name)[0]
            series,loss=path(A,B,y,w,name,row.lr,s)
            return np.c_[start,series],loss
        a,c=runone(seed);b,d=runone(seed+200)
        preds[te]=(a+b)/2;train[j]=np.mean([c,d],0)
        if seed==147:
            ref=np.load('priv7/'+m+'_'+name+'.npz')['pred'][te,lrs.index(row.lr)]
            np.testing.assert_array_equal(preds[te,1:],ref)
    np.savez_compressed(f'priv7/epoch_{m}_{seed}.npz',P=preds,train=train)
    print(m,seed,flush=True)
if __name__=='__main__':compute(sys.argv[1],int(sys.argv[2]))
