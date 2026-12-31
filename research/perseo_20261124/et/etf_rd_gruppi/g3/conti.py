from apprendi import *
import os
names='ZAVTBMNPC'
def run(e,g):
    t0=time.time()
    ids,w,q,sim,audit,h,end=ctx(e,g);m=e['m']
    z=load(file(e,g))
    np.testing.assert_array_equal(h,z['h']);np.testing.assert_array_equal(end,z['end'])
    gates,info=learn(e,g,ids,w,q,h,z)
    log={};mat={}
    for key in names:
        if key in ['C','Z']:adj=q;band=.05 if key=='C' else .01
        else:adj=adjust(q,h,end,gates[key]);band=.01
        if key in gates:info['gate_'+key]=gates[key]
        for sc in S:
            tok=sc+key
            if key=='Z':
                y,o=z[sc],z[sc+'o'];a=audit(sc,y,o)
            elif band==.01 and np.array_equal(q,adj):
                y,o=z[sc],z[sc+'o'];a=audit(sc,y,o)
            else:
                y,o,l,c=sim(sc,adj,band=band)
                assert l[-1]<1.e-6 and c['anticipati']==0
                a=audit(sc,y,o,adj)
            mat[tok]=y;mat[tok+'o']=o
            log[tok]=[a[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')]
            if g=='FULL' and key in ('P','C'):
                for j in (36,48,72):
                    cut=int(e['mo'][j])
                    r,s,*_=sim(sc,adj,end=cut,band=band)
                    np.testing.assert_array_equal(r,y[:cut+1]);np.testing.assert_array_equal(s,o[o['day']<cut])
    np.savez(file(e,g,'conto'),**mat,**info,**{'check_'+k:v for k,v in log.items()})
    print(m,g,len(h),int((info['sel']>=0).sum()),round(time.time()-t0,2),flush=True)
def main(ms,gs):
    for m in ms:
        e=area(m);market(e)
        for g in gs:
            if file(e,g,'conto').exists():continue
            if not file(e,g).exists():
                if g=='FULL':generate(e,g)
                else:
                    for j in range(600):
                        if file(e,g).exists():break
                        time.sleep(2)
            run(e,g)
if __name__=='__main__':main(['TR','USA','EU'],sys.argv[1:] or G)
