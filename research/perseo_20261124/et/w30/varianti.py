"""W30B. Estensione esplorativa su interazioni, senza lettura delle prestazioni."""
from regole import *
extra='SOLO_C SOLO_R NEUTRA INGRESSO SINGOLA CONFERMA RIPRESA DOPPIA SOLO_STOP SOLO_TEMPO'.split()
labels=names+extra
def ricette(z,market,end):
    r,l,o=market
    base,flag,why=segnali(z,market,end)
    c,rec,gr,fr=flag.T
    z0=base['DIRETTA'];bp=base['BP'];fermo=base['FERMO']
    def alt(cf=c,rf=rec,gf=None,stop=True,tempo=True):
        w=z0[1] if gf is None else np.where(gf,z0[1],fermo[1])
        return (z0[0],w,z0[2],z0[3],np.where(cf,z0[4],bp[4]),z0[5],np.where(rf&stop,z0[6],1.),np.where(rf&tempo,z0[7],0))
    conf=c&(why[:,2]<0)&(why[:,7]<.40)
    confirmG=(why[:,5:7]>0)&(why[:,4,None]<.4)
    d=np.arange(z['mo'][27],end)
    j=np.minimum(z0[0][d],len(z['keep'])-1)
    w=bp[1][d]
    v=r[(o+d)[:,None,None]-np.array([2,1])[None,:,None],j[:,None,:]]
    rise=np.zeros(len(c),bool)
    rise[d]=(np.where(w[:,None,:]>0,w[:,None,:]*v,0).sum(2)>0).all(1)
    x=dict(SOLO_C=alt(rf=rec&~c),SOLO_R=alt(cf=c&~rec),NEUTRA=alt(cf=c&~rec,rf=rec&~c),
        INGRESSO=alt(gf=~c[:,None]),SINGOLA=alt(gf=~c[:,None],rf=rec&~c),
        CONFERMA=alt(cf=conf),RIPRESA=alt(cf=c&~rise),DOPPIA=alt(gf=confirmG),
        SOLO_STOP=alt(tempo=False),SOLO_TEMPO=alt(stop=False))
    assert list(x)==extra
    return x
