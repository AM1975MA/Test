from regole32 import *
ulteriori=dict(R_DEBOLE='TEMPI',C_DEBOLE='TEMPI',R_SCARTO='TEMPI',C_SCARTO='TEMPI',
     BP_E0='BP',BP_MERCATO='BP',BP_MODELLO='BP',ST_MERCATO='STOP_STRETTO',ST_MODELLO='STOP_STRETTO',ME_SINGOLA='SINGOLA')
aggiunte=list(ulteriori)
def ricette(z,d,fer,state,dist,end):
    book,aux=proposte(z,d,fer,state,dist,end)
    x,w,mode,br,cap,sh,mm,delta=book['TEMPI']
    cc=len(z['keep']);t=np.arange(end);h=d['ix'].searchsorted(t,'right')-1
    assert (h>=0).all()
    j=d['debole'][h];alt=d['candidato'][h];s=d['attese'][h,j];m=np.median(s,1)
    ok=(fer[t,j]>0)&(alt<cc)&np.isfinite(m)
    out={};flags={}
    for tag,mask in [('DEBOLE',(m<0)&((s<0).sum(1)>=2)),('SCARTO',d['score_alt'][h]>m+np.log(1.0035))]:
        a=t[ok&mask];b=j[a];flags[tag]=ok&mask
        ids=x.copy();ids[a,b]=alt[a];temp=w.copy();temp[a,b]=0.
        assert (ids[a,0]!=ids[a,1]).all() and (ids[a,b]!=x[a,b]).all() and z['keep'][ids[a,b]].all()
        shift=delta.copy();shift[a,b]=0
        out['R_'+tag]=ids,w,mode,br,cap,sh,mm,shift
        out['C_'+tag]=x,temp,mode,br,cap,sh,mm,delta
    for k,g in [('BP_E0','E0'),('BP_MERCATO','MERCATO'),('BP_MODELLO','MODELLO'),('ST_MERCATO','MERCATO'),('ST_MODELLO','MODELLO'),('ME_SINGOLA','MERCATO')]:
        src=book[ulteriori[k]]
        veto=(book[g][1].sum(1)==0)&(w.sum(1)>0)
        out[k]=(src[0],src[1]*(~veto[:,None]),*src[2:])
    return out,flags
