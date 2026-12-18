from learn import *
def verify(m):
    d=inputs(m);day=d['day'];n=len(day);st=np.load(O/(m+'_states.npz'))
    out=[];quality=[]
    for h in [5,610]:
        end,y,ok=target(d,h)
        frozen=st['h%d_2023'%h]
        for yr in [2024,2025,2026]:
            idx=(day>=str(yr))&(day<str(yr+1))
            for mo in sorted(set(day[idx].astype('U7'))):
                z=(day.astype('U7')==mo)[:,None]&(d['risk']>0)
                i,j=np.nonzero(z&ok)
                if not len(i):continue
                risk=(d['risk'][i,j,None]&bits)>0
                truth=(y[i,j,None]&bits)>0
                fake={'ctx':d['ctx'][i,j][None],'rows':[np.arange(len(i))]}
                p=predict(frozen,fake,0)[-1]
                err=((p-truth)**2*risk).sum(0)/np.maximum(1,risk.sum(0))
                for k,tag in enumerate(tags):out.append([m,h,mo,tag,err[k]])
    for h in H:
        end=10 if h==610 else h
        row=np.nonzero((d['risk']>0)&(day[:,None]>='2024'))
        total=np.array([((d['risk'][row]&b)>0).sum() for b in bits])
        pending=np.array([((d['risk'][row][row[0]+end>=n]&b)>0).sum() for b in bits])
        for k,tag in enumerate(tags):quality.append([m,h,tag,total[k],pending[k]])
    return out,quality
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(verify,markets))
    x=pd.DataFrame(sum([x for x,y in r],[]),columns='m h month tag frozen'.split())
    y=pd.DataFrame(sum([y for x,y in r],[]),columns='m h tag total pending'.split())
    save(x,'frozen');save(y,'pending')
