"""G7D. Variazioni di capienza con le regole del conto congelate."""
import subprocess,inspect
from conti7 import *
def patch():
    s=Path('g3/rapido.cpp').read_text()
    s=change(s,'for(int k=0;k<n;k++){','double real=countlog[9];for(int k=0;k<n;k++){double *log=countlog+10*k;')
    for t in ['med','vol']:s=change(s,'floor(fraction*'+t+'[l])','floor(real*'+t+'[l])')
    s=change(s,'if(want>0){','if(want>0){if(qty.count(j))log[1]++;')
    s=change(s,'if(qty.count(j))memo.insert(j);','if(qty.count(j)){log[2]++;memo.insert(j);}')
    s=change(s,'delta=fill(j,qty[j]);','delta=fill(j,qty[j]);if(delta<qty[j]){log[3]++;if(delta==0)log[4]++;}')
    s=change(s,'if(delta==0)continue;','if(want<0){log[5]++;if(want!=delta)log[6]++;}if(delta==0)continue;')
    s=change(s,'if(v>0){save','log[7]++;if(v<pos[j])log[8]++;if(v>0){save')
    s=change(s,'countlog[k]=pos.size();','log[0]=pos.size();')
    (P7/'cap.cpp').write_text(s)
    subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g7priv/cap.cpp -o g7priv/cap.so'.split(),check=True)
    s=change(inspect.getsource(compiled),"P/'rapido.so'","P7/'cap.so'")
    s=change(s,'def fast(sc,quote=q,band=.01):','def fast(sc,quote,real,band=.01):')
    s=change(s,'cnt=np.zeros(n)','cnt=np.zeros((n,10));cnt[0,9]=real')
    d=globals().copy();exec(s,d);return d['compiled']
def metrics(fast,obj,sc,frac,e):
    j,w,q=obj;inp=getclosurevars(fast).nonlocals['inp']
    inp[13]=np.ascontiguousarray(j,'i');inp[14]=np.ascontiguousarray(w,float)
    y,o,c=fast(sc,q,frac);cnt=c.sum(0)
    assert cnt[1]-cnt[2]-cnt[4]==(o['qty']>0).sum()
    assert c[:,0].max()<30 and (y>0).all()
    k=o['day'].astype(int);d=o['id'].astype(int);unit=np.abs(o['qty'])
    traded=np.bincount(k*e['op'].shape[1]+d,weights=unit)
    limit=np.floor(frac*np.minimum(e['med'][k,d],e['vol'][k,d]))
    assert (traded[k*e['op'].shape[1]+d]<=limit).all()
    return y,o,c,dict(proposte=cnt[1],limite_o_assente=cnt[2],acq_incompleti_volume=cnt[3],di_cui_zero=cnt[4],vendite=cnt[5],vendite_incomplete=cnt[6],stop_richiesti=cnt[7],stop_incompleti=cnt[8])
def run(e,g,factory,rows,matrix):
    m=e['m'];mo=e['mo'];obj=read(m,g);full=g=='FULL';fast=factory(e,g)[0];ref=load(P7/f'{m}_{g}_libro.npz');paths={}
    for lag in (1,2):
        orig='c'+str(lag)
        for label,frac in [('10',.1),('3',.03),('1',.01),('01',.001)]:
            for typ in (['entrambi','eseguito'] if full and frac<.1 else ['entrambi']):
                sc=orig+typ+label
                S[sc]=(lag,.1 if typ=='eseguito' else frac,15,10)
                S[sc+'x']=(lag,frac,15,10);values={}
                for tag in ['I','Z','I150','B']:
                    y,o,c,logs=metrics(fast,obj[tag],sc,frac,e);values[tag]=y
                    if frac==.1:verify(y,o,ref[orig+tag],ref[orig+tag+'o'])
                    if full:
                        paths[sc+tag]=y;paths[sc+tag+'o']=o;paths[sc+tag+'c']=c
                    rows.append(dict(area=m,gruppo=g,ritardo=lag,limite=100*frac,tipo=typ,modello=tag,**logs,**risk(e,y,o,sc+'x',values['I'])))
                if full:
                    for b,a in [('I150','Z'),('B','Z'),('B','I150'),('B','I')]:
                        matrix[m,sc,a+'_'+b]=1e4*(monthly(values[b],mo)-monthly(values[a],mo))
    if full:np.savez_compressed(P7/f'{m}_stress.npz',**paths)
def summary(rows):
    a=out(rows,'capienze_tutte',True);d=a[a.gruppo=='FULL']
    out(d[['area','ritardo','limite','tipo','modello','finale','calo','stallo','triennio','ord22','forti','altri69','cassa','incomplete','residuo_max','proposte','limite_o_assente','acq_incompleti_volume','vendite_incomplete','stop_incompleti']],'capienze')
    idx=['area','gruppo','ritardo','limite'];w=a[(a.gruppo!='FULL')].set_index(idx)
    summary=[]
    for b,a in [('I150','Z'),('B','Z'),('B','I150'),('B','I')]:
        x=w[w.modello==b];y=w[w.modello==a]
        assert x.index.equals(y.index)
        u=pd.DataFrame(dict(saldo=100*(x.finale/y.finale-1),stallo=x.stallo-y.stallo,ord=x.ord22-y.ord22,forti=x.forti-y.forti)).reset_index()
        for (m,lag,frac),v in u.groupby(['area','ritardo','limite']):
            assert len(v)==30
            summary.append(dict(area=m,ritardo=lag,limite=frac,confronto=a+'_'+b,saldo_med_pct=v.saldo.median(),positivi=(v.saldo>1e-8).sum(),ord22_med_pp=v.ord.median(),migliori22=(v.ord>1e-8).sum(),forti_med_pp=v.forti.median(),forti_migliori=(v.forti>1e-8).sum(),stallo_med=v.stallo.median(),stallo_minore=(v.stallo<0).sum(),tutti=((v.stallo<0)&(v.saldo>=0)&(v.ord>0)&(v.forti>=0)).sum()))
    out(summary,'capienze_meta')
if __name__=='__main__':
    factory=patch();rows=[];matrix={};start=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            run(e,g,factory,rows,matrix)
            if g in ['FULL','05B','10B','15B']:print(m,g,round(time.time()-start,1),flush=True)
    summary(rows);confidence(matrix,'bande_cap')
