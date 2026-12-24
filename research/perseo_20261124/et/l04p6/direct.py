"""Frozen P6 decisions only. No scoring inputs."""
from forecast import *
for f in ['locked','input']:subprocess.run(['sha256sum','--quiet','-c','p6/'+f+'.sha256'],check=True)
Path('privD').mkdir(exist_ok=True)
table=[]
for m in areas:
    a=dict(np.load('priv6/'+m+'.npz'));r=dict(np.load('priv2/'+m+'.npz'))
    month=r['X'][:,-1].astype(int);fam=r['X'][:,2].astype(int);gr=a['mapping']
    C=a['calls'];S=C[:,0];stop=C[:,1]
    M=np.where(a['base'][21:,4][month]>=.5,1,-1)!=stop
    A=np.zeros(len(S),bool)
    for k,date in enumerate(r['dates']):
        here=month==k
        for i,z in enumerate(a['rows'][k+21]):
            if not z[2]:continue
            was=1 if z[6]>=.5 else -1
            if (z[8]>=.5)!=(was>0) or (z[5]>=.5)==(was>0):continue
            A|=here&(stop==was)&(gr>=0)&(gr!=i)&~np.isin(fam,fam[here&(gr==i)])
        mask=here&(stop!=S)
        table.append(dict(m=m,date=date,eligible=sum(mask),M=sum(mask&M),A=sum(mask&A),both=sum(mask&M&A),breadth5=a['base'][k+21,4]))
    assert (stop[stop!=S]==a['s'][stop!=S]).all()
    choices=[S,stop,C[:,4]];labels=['S','StopV3','Prop']
    for name,i in [('P',4),('V',1)]:
        for code,t in [('M',M),('A',A),('MA',M|A)]:
            choices.append(np.where(t,S,C[:,i]));labels.append(name+code)
    np.savez_compressed('privD/'+m+'.npz',calls=np.column_stack(choices),labels=labels,M=M,A=A,s=a['s'],regular=a['regular'])
save(table,'p6/direct_predictions.csv')
