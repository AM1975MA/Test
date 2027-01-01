"""G7F2. Replica del contrasto in ogni metà. Etichette fisse."""
from lati import *
def main2():
    factory=sides();panel=[];loo=[];matrix={};start=time.time()
    t=pd.read_csv(P7/'lati_tutti.csv').query("lato=='differenza'").set_index(['area','gruppo','scenario','modello','periodo'])
    for m in AREAS:
        e=area(m);mo=e['mo']
        for g in G:
            obj=read(m,g);fast=factory(e,g)[0];inp=getclosurevars(fast).nonlocals['inp']
            for lag in (1,2):
                sc='c'+str(lag)
                for tag in ['Z','I150','B']:
                    base=dict(area=m,gruppo=g,scenario=sc,modello=tag);x={}
                    j,w,q=obj[tag];inp[13]=np.ascontiguousarray(j,'i');inp[14]=np.ascontiguousarray(w,float)
                    for a,b in [(10,10),(1,10),(10,1),(1,1)]:
                        tok=sc+tag+'_'+str(a)+'_'+str(b);S[tok]=(lag,a/100,15,10)
                        y,o,c=fast(tok,q,b/100);x[a,b]=100*np.diff(np.log(y))
                    loss=x[10,10]-x[1,1];dif=x[10,1]-x[1,10];v={}
                    for sign,p in [(1,'forti'),(-1,'altri69')]:
                        dm=np.repeat(MASK[p],np.diff(mo))
                        u=dif[dm]*sign
                        np.testing.assert_allclose(u.sum()*sign,t.loc[(m,g,sc,tag,p),'perdita_log'],atol=1.e-8)
                        v[p]=u.sum();v[p+'3']=u.sum()-np.sort(u[u>0])[-3:].sum();v[p+'tot']=loss[dm].sum()
                    panel.append(dict(**base,**v))
                    if g=='FULL':
                        z=100*np.add.reduceat(dif,mo[:-1]);a=MASK['forti'];b=~a;u=z[a].mean();w=z[b].mean()
                        matrix[m,sc,tag]=u-w+a*(z-u)/a.mean()-b*(z-w)/b.mean()
                        for y in range(2020,2027):
                            keep=~MASK['a'+str(y)]
                            x1=z[keep&a].mean();x2=z[keep&b].mean()
                            loo.append(dict(**base,escluso=y,forti=x1,altri=x2,scarto=x1-x2,concordi=int(x1>0 and x2<0)))
        print(m,round(time.time()-start,1),flush=True)
    data=out(panel,'contrasto_tutto',True);out(loo,'esclusioni_anno')
    rows=[]
    for (m,sc,tag),f in data[data.gruppo!='FULL'].groupby(['area','scenario','modello']):
        a=f.forti>1.e-8;b=f.altri69>1.e-8;sel=a&b;both=sel&(f.fortitot>1.e-8)&(f.altri69tot>1.e-8)
        r=(f.forti3>1.e-8)&(f.altri693>1.e-8)
        pair=lambda x:x.groupby(f.gruppo.str[:2]).all().sum()
        assert len(f)==30
        rows.append(dict(area=m,scenario=sc,modello=tag,forti=a.sum(),altri69=b.sum(),concordi=sel.sum(),coppie=pair(sel),restrittivo=both.sum(),coppie_restrittivo=pair(both),senza3=r.sum(),coppie_senza3=pair(r)))
    out(rows,'contrasto_meta');confidence(matrix,'bande_contrasto')
if __name__=='__main__':main2()
