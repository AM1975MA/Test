"""PR8 A. RQK sulla stessa informazione e la stessa politica di sostituzione di PR7."""
import sys
sys.path.insert(0,'pr7')
from simili import *
P8=Path('priv8');O8=Path('pr8/out');(P8/'tc').mkdir(exist_ok=True,parents=True)
def write(rows,k,priv=False):
    pd.DataFrame(rows).to_csv((P8 if priv else O8)/(k+'.csv'),index=False,float_format='%.12g')
def tc8(tag,y):
    (P8/'tc'/(tag+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),benchmark_sharpe=0,mar=0,periods_per_year=252)))
def swap8(a,j,w,x,y):
    """Il posto ceduto deve essere presente nella posizione alla vigilia. Se coincide col nuovo nome il rinvio è ridondante."""
    m=np.full_like(a['swap'],-1)
    for h,end in zip(a['h'],a['end']):
        for t in range(h,end):
            used=set(x[t,y[t]>0])
            for i,old in enumerate(a['swap'][t]):
                if old<0 or y[t,i]<=0:continue
                k=np.flatnonzero((j[h-1]==old)&(w[h-1]>0))
                assert len(k)==1;k=k[0];prev=x[h-1,k]
                if y[h-1,k]<=0 or prev in used:continue
                m[t,i]=prev;used.add(prev)
    return m
def main():
    lib.init();e=area('TR');mo=e['mo'];bm=int(e['bm'])
    u,A,j,w,q,av,same,bw=leggi()
    proc=procedura(e)
    f,t,a,_,B=lib.PRE(e,'FULL',lib.F[0]);fk=lib.PRE(e,'FULL',lib.F[1])[0]
    rq=t['RQ'];xday=np.where(e['days'][a['h']].astype('datetime64[D]')==np.datetime64('2022-04-04'))[0]
    assert len(xday)==1 and rq[xday].all()
    no=rq.copy();no[xday]=False
    plans8={'G6B':(f,t['Z']),'K':(fk,t['Z']),'RQ':(f,rq),'RQK':(fk,rq),'spostato':(fk,np.r_[False,rq[:-1]]),'senzaAprile':(fk,no)}
    ref=np.load('priv6/calcolo.npz');old=np.load('priv7/proxy.npz')
    out={};rows=[];agg=[];bands=[];runs=[];deltas=[];effects=[]
    apr=pd.read_csv('pr6/out/aprile.csv').set_index('ritardo')
    original=dict(a)
    for i,g in enumerate(G):
        if i==0:jj,ww=j[0],w[0];swap=a['swap']
        else:
            jj,ww,st=proc(j[0],w[0],B[:,0],A[i-1])
            swap=swap8(original,j[0],w[0],jj,ww)
        for fun in [f,fk]:getclosurevars(fun).nonlocals['a']['swap']=swap
        # I segnali del completo rimangono invariati. Ogni mappa riparte dalle sue identità originali.
        for d in [2,1,0]:
            for label,(fn,sig) in plans8.items():
                py=i in (0,1,2,15,29,30)
                y,o,c,err=execute(fn,sig,B,jj,ww,'n'+str(d),py)
                if i:assert (A[i-1,o['id']]|(o['id']==bm)).all()
                if label=='G6B' and i:verify(y,o,old[g+'_simileC'+str(d)],old[g+'_simileC'+str(d)+'o'])
                if label in ('G6B','RQK') and not i:
                    name='FULLn'+str(d)+label;verify(y,o,ref[name],ref[name+'o'])
                if not i and label=='senzaAprile':assert abs(y[-1]-apr.loc[d,'saldo'])<1e-5
                name=g+'_'+str(d)+label;out[name]=y;out[name+'o']=o
                count=sum(np.any(c[l:r,2:]>0) for l,r in zip(a['h'],a['end']))
                h=int(xday[0])
                rows.append(dict(gruppo=g,d=d,lab=label,**metrics(y,mo),**trace(e,y,o),rinvii=count,aprile=int(c[a['h'][h]:a['end'][h],2:].any()),err=err,python=int(py)))
        print(g,flush=True)
    data=pd.DataFrame(rows);write(data,'conti',True);np.savez_compressed(P8/'conti.npz',**out)
    rng=np.random.default_rng(20270102)
    ix=dict(mo=mo,rng=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82])
    for zona,gs in [('TR',G[:1]),('media30',G[1:])]:
        for d in [2,1,0]:
            curves={l:[out[g+'_'+str(d)+l] for g in gs] for l in plans8}
            for l,c in curves.items():
                part=data[(data.d==d)&(data.lab==l)&data.gruppo.isin(gs)]
                base=curves['G6B']
                r,v=valuta((base,c),l,zona,d,ix)
                r.update(part[['calo','vol','spese','ordini','rinvii','aprile','pos22','pos47']].mean().to_dict(),positivi22=int((part.r22>0).sum()),err=part.err.max(),py=part.python.sum(),distinte=len({hashlib.sha256(y.round(7).tobytes()).hexdigest() for y in c}))
                if l!='G6B':bands.append(v);runs.append(r)
                agg.append(r)
                if d==2 and l in ('G6B','RQK','senzaAprile','spostato'):tc8(zona+l,np.mean(c,axis=0))
            for l in ['G6B','K','RQ','spostato','senzaAprile']:
                diff=np.array(curves['RQK'])[:,-1]-np.array(curves[l])[:,-1]
                effects.append(dict(paniere=zona,ritardo=d,rispetto=l,differenza=diff.mean(),mediana=np.median(diff),meglio=(diff>1e-7).sum(),pari=(abs(diff)<=1e-7).sum(),peggio=(diff< -1e-7).sum()))
    df=pd.DataFrame(runs);v=np.stack(bands);s=v.std(1,ddof=1)
    critical=np.quantile(np.max(np.abs((v-df.pct.to_numpy()[:,None])/s[:,None].clip(min=1e-10)),axis=0),.95)
    for i,r in enumerate(runs):r.update(basso=r['pct']-critical*s[i],alto=r['pct']+critical*s[i])
    write(agg,'trasferimento');write(effects,'effetti')
if __name__=='__main__':main()
