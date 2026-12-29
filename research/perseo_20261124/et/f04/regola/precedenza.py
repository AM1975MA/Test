"""F04. Correzione ripetibile del solo spareggio in testa con Ridge. Nessuna riscrittura dell'originale."""
import hashlib,zipfile,sys
from pathlib import Path
from alberi import read,panel,verify,GROUPS,OUT,F02,save
import numpy as np
from scipy.stats import rankdata
verify()
src=zipfile.ZipFile(F02).read('F02/proposte.py')
assert hashlib.sha256(src).hexdigest()=='c07e5c2f6ac961f9eeeb829c856a4c2f7b5f704a7322da980b064c4d6cc43376' and __debug__
s=src.decode()
def change(k,v):
    global s
    assert s.count(k)==1
    s=s.replace(k,v)
change('    t=pred[', '    from fractions import Fraction\n    t=pred[')
change('            for j,v in enumerate(choices):hist[j].append((h+21,score[v]))',"""            ranks=np.zeros(l.shape[1],dtype=int)
            ranks[ids[ok]]=(2*rankdata(z[ok])).astype(int)
            den=int(ok.sum()+1)
            for j,v in enumerate(choices):hist[j].append((h+21,score[v],ranks[v],den))""")
change('value for h,value in hist[j][-36:]','value for h,value,num,den in hist[j][-36:]')
change('            return np.where(cnt>=12,r.argmax(0),0),cnt',"""            win=np.where(cnt>=12,r.argmax(0),0)
            for k in np.flatnonzero(win):
                # Verifica esatta del massimo di R attraverso le differenze razionali su mesi comuni.
                obs=[(num[:,k],d) for c,(_,_,num,d) in zip(common[:,k],hist[j][-36:]) if c]
                assert len(obs)==cnt[k]
                if all(sum(Fraction(int(v[0]-v[q]),d) for v,d in obs)>=0 for q in (1,2,3)):win[k]=0
            return win,cnt""")
(OUT/'proposte_F04.py').write_text(s)
class Ranking:
    @staticmethod
    def rank(x):
        z=rankdata(x,nan_policy='omit')
        return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
class P:ranking=Ranking
exec(s[s.index('def pick'):s.index('def local')])
source=Path(sys.argv[4])
rows=[]
for m in ['USA','EU','TR']:
    days,l,off,mo=panel(m)
    for g in GROUPS:
        b=read('pred',g,m); base=read('seg',g,m)
        n=len(b['audit']);a,log=choose(b,l,off,n)
        alt=source/f'corrette_{g}_{m}.npy'
        old=base['pairs']
        np.testing.assert_array_equal(a[:,:4],old[:,:4])
        np.testing.assert_array_equal(a[:,4:],np.load(alt) if alt.exists() else old[:,4:])
        ch=(a!=old).any(-1)
        if ch.any():np.save(OUT/alt.name,a[:,4:])
        for end in (24,48,72):
            cut=mo[end];j=int((base['ix']<cut).sum())
            aa,ll=choose(b,l[:off+cut],off,j)
            np.testing.assert_array_equal(a[:j],aa)
            np.testing.assert_array_equal(log[:j],ll)
        rows.append(dict(area=m,gruppo=g,revisioni=n,revisioni_diverse=int(ch.any((1,2)).sum()),voti_diversi=int(ch.sum()),tagli=3,differenze_replica=0))
    print(m,len(rows),flush=True)
save('esito.csv',rows)
