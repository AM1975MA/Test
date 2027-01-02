"""Riconoscimento distinto dal sostituto correlato e dall'esposizione effettiva."""
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1]
PW=ROOT/'priv8';OH=ROOT/'pr8/out'
eventi=[('chip','2024-01','VVSM.DE','SEC0.DE',r'semiconduc'),('cina_tech','2024-09','CBUK.DE','XCS7.DE',r'china.*(?:technolog|internet)|(?:technolog|internet).*china'),('blockchain','2023-12','BLCH.DE','DAVV.DE',r'blockchain|digital assets|bitcoin|crypto')]
def labels():
    n=np.load(ROOT/'tmp8/data/conto_TR/assi.npz')['names']
    return pd.read_csv(ROOT/'tmp8/data/W17/privato/universo.csv').query("market=='TR'").set_index("ticker").loc[n].reset_index()
def info(u= None):
    if u is None:u=labels()
    return np.flatnonzero(u.gruppo17.isin(u.loc[u.symbol.isin([r[2] for r in eventi]),'gruppo17']))
def campo(u,pat):
    return u.motivo.fillna('').str.contains(pat,case=False).to_numpy()
def ids(u,s):
    x=np.flatnonzero(u.symbol==s);assert len(x)==1;return x[0]
def ref():
    z=np.load(ROOT/'sim13r/TR_piani.npz');j,w,q=[z['FULL_Z_'+t] for t in ('ids','w','q')]
    s=q.sum(1);b=q[:,1];att=s-np.where(b==.25,0,np.minimum(b*1.5,s))
    return np.where((w>0)&(att[:,None]>0),j,-1)
def go():
    import sys
    sys.path.insert(0,str(ROOT/'pr7'))
    from nome import leggi,G
    u0,A,j,w,q,av,same,bw=leggi()
    u=labels();assert len(info(u))==3
    d=np.load(ROOT/'priv6/calcolo.npz');days=d['days'].astype('datetime64[M]').astype(str)
    name=ref();absent=~A[:,info(u)].any(1);assert absent.sum()==3
    detail=[];stats=[]
    picks=np.where(bw>0,j,-1)
    np.testing.assert_array_equal(picks[0],name)
    px=np.load(ROOT/'sim8/TR_mercato.npz')['ok']
    for theme,m,t,s,pat in eventi:
        src=ids(u,t);alt=ids(u,s);group=campo(u,pat);days0=np.flatnonzero((days==m)&(name==src).any(1))
        assert len(days0)>0
        for g in range(1,len(G)):
            h=g-1
            if A[h,src]:continue
            local=picks[g]
            held=np.zeros((len(days),len(u)),int);o=d[G[g]+'n2G6Bo']
            np.add.at(held,(o['day'],o['id']),o['qty'].astype(int))
            held=held.cumsum(0);assert held.min()>=0 and not held[:,src].any()
            is_theme=np.isin(local,np.flatnonzero(group)).any(1)
            is_alt=(local==alt).any(1)
            act=days0[days0+2<len(days)]+2
            detail.append(dict(tema=theme,mese=m,gruppo=G[g],tutte=int(absent[h]),giorni=len(days0),teorico=int((A[h]&group&px[days0[0]-1]).any()),simile=int(A[h,alt]),primo=int(is_theme[days0[0]]),tema_stesso_periodo=int(is_theme[days0].any()),sostituto=int(is_alt[days0].any()),tema_o_sostituto=int((is_theme|is_alt)[days0].any()),presente_conto=int((held[act][:,group]>0).any()),mese_intero=int(is_theme[days==m].any()),nome_originale=int((local==src).any())))
    f=pd.DataFrame(detail);assert len(f)==45 and f.nome_originale.sum()==0
    f.to_csv(PW/'temi.csv',index=False)
    for (b,m),x in f.groupby(['tema','mese']):
        for rule,a in [('assente',x),('tutte_assenti',x[x.tutte>0])]:
            stats.append(dict(tema=b,mese=m,filtro=rule,n=len(a),piani=x.giorni.iloc[0],**a.iloc[:,5:].sum().to_dict()))
    pd.DataFrame(stats).to_csv(OH/'temi.csv',index=False)
if __name__=='__main__':go()
