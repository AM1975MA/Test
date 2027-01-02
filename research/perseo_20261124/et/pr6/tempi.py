"""Disponibilità logica dei dati. Non certifica la pubblicazione storica."""
import sys,ast
from pathlib import Path
sys.path.insert(0,'pr5')
from libero import *
OUT=Path('pr6/out');PRV=Path('priv6');D6=PRV/'analisi'
def fun(fn,names):
    d=dict(np=np,pd=pd)
    for t in ast.parse(Path(fn).read_text()).body:
        if isinstance(t,ast.FunctionDef) and t.name in names.split():exec(ast.unparse(t),d)
    return d
def go():
    e=area('TR');days=e['days'];mo=e['mo']
    vals=fun('g8/cambio.py','propose variables');d=fun('g8/stima.py','fit');d['LAM']=np.array([10.,1.,.1])
    fit=d['fit'];F=fun(D6/'f13/segnali.py','stati calendario target fit flags');F.update(fun(D6/'f13/criteri.py','eta'))
    u=load('sim3/TR_nav.npz');info=[]
    assert not np.any(np.diff(days)<=np.timedelta64(0,'D'))
    with np.load('tmp8/data/conto_TR/barre.npz') as z:
        o,lo,hi,close,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
        valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(close>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
        med=pd.DataFrame(np.where(valid,vol,0.)).rolling(20).median().shift().to_numpy()
        np.testing.assert_array_equal(med,e['med'])
        np.testing.assert_array_equal(z['pc'],e['pc'])
    for g in G:
        plan=tuple(e['pp'][g+'_Z_'+k] for k in ['ids','w','q'])
        a=load('g8priv/TR_'+g+'_eventi.npz');m=load('g8priv/TR_'+g+'_scenari.npz');v=load('g9priv/TR_'+g+'_stime.npz')
        mat=load('g8priv/TR_'+g+'_H.npz')
        h,end,link,ss=vals['propose'](e,plan)
        for k,r in zip(['h','end','swap'],[h,end,ss]):np.testing.assert_array_equal(r,a[k])
        feats=[]
        for t,(old,new) in zip(h,link):
            # Righe dei prezzi strettamente prima dell'indice del piano.
            short={k:e[k][:t] for k in ['op','div','gap','ok']};short['med']=med[:t+1]
            x=vals['variables'](short,tuple(y[:t+1] for y in plan),{k:mat[k][:t+1] for k in ('alpha','subid','subw')},t,old,new)
            feats.append(x[:13])
        feats=np.array(feats);np.testing.assert_allclose(feats,a['x'][:,:13],atol=2.e-12,rtol=0.)
        scores=[]
        for k in ['c1','c2','v1','v2']:
            p=fit(feats,m[k],h)[0]
            np.testing.assert_allclose(p,m['p'+k],rtol=1.e-9,atol=1.e-8)
            for cut in [mo[24],mo[48],mo[72]]:
                i=h<cut;r=fit(feats[i],np.where(h[i]+11<cut,m[k][i],np.nan),h[i])[0]
                np.testing.assert_allclose(p[i],r,rtol=0.,atol=1.e-10)
            scores.append(p)
        rq=(feats[:,:3]<0).all(1)&(feats[:,4]==1)&(np.min(scores,axis=0)>0)
        np.testing.assert_array_equal(rq,v['RQ']>0)
        z=load(D6/f'sim13/TR_{g}_fit.npz')
        tab=dict(gruppo=g,eventi=len(h),rinvii=rq.sum(),stime_g8=4*len(h),scarti_rq=0)
        for pref in ['m','w']:
            date=z[pref+'_h'];last=z[pref+'_ultimo']
            assert np.all((last<0)|(last<=date[:,None]-5))
            tab[pref+'_date']=len(date)
            tab[pref+'_min_lag']=np.min((date[:,None]-last)[last>=0])
        info.append(tab)
        if g=='FULL':print(tab,flush=True)
    df=pd.DataFrame(info)
    print(df.sum(numeric_only=True),flush=True)
    df.to_csv(PRV/'tempi.csv',index=False)
    return df
if __name__=='__main__':go()
