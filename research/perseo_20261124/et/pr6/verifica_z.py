from tempi import *
def check():
    e=area('TR');days=e['days'];mo=e['mo'];n=len(days)
    month=np.minimum(81,np.searchsorted(mo,np.arange(n),'right')-1)
    f=fun(D6/'f13/segnali.py','stati calendario target fit flags');f.update(fun(D6/'f13/criteri.py','eta'))
    u=load('sim3/TR_nav.npz');l=load(D6/'sim11/TR_nav.npz')
    t=load(D6/'sim11/TR_piani.npz');w=load(D6/'sim12/TR_pesi.npz');fx=load(D6/'sim12/TR_piani.npz')
    weeks=pd.read_csv(D6/'sim11/TR_settimane.csv')
    h0=pd.read_csv('g8priv/origini_tutte.csv').query("area=='TR'").set_index('gruppo')
    np.testing.assert_array_equal(days,u['days']);np.testing.assert_array_equal(days,l['days'])
    result=[];A=np.testing.assert_array_equal
    for g in G:
        H,I=[u[f'lungo_{g}_c1_{k}'] for k in 'HI'];T=l[f'lungo_{g}_c1_T'];qt=t[g+'_T_q']
        s=weeks.query("gruppo==@g")
        assert ((s.ultimo<0)|(s.ultimo<=s.h-5)).all()
        h=h0.loc[g];assert h.note_prima==h.formazioni and h.mancate==0
        # F12. Il voto di stallo F usa soltanto gli esiti conclusi. Le quote diverse da T sono quelle di Y.
        for tag in ['variabili','stallo']:
            end=w[g+'_'+tag+'_voti'][:,1];assert ((end<0)|(end<=mo[:-1]-5)).all()
        stall=np.array([b>0 and f['eta'](H)[b-1]>=63 for b in mo[:-1]])
        firm=np.array([b>=64 and I[b-1]/I[b-64]>max(1.,H[b-1]/H[b-64]) for b in mo[:-1]])
        q=qt.copy();who=w[g+'_stallo_scelte'][:,0]
        add=(who[month]==3)&stall[month]&firm[month]&(q.sum(1)==1)&(q[:,1]<.75)
        q[add]+=np.array([-.25,.25])
        A(q,fx[g+'_F_q'])
        z=load(D6/f'sim13/TR_{g}_fit.npz');both=[]
        for weekly,pref in [(False,'m'),(True,'w')]:
            data=f['fit'](days,H,T,I,weekly)
            for key in ['h','ultimo','x','pred','base','scelta']:
                np.testing.assert_allclose(data[key],z[pref+'_'+key],rtol=0.,atol=2.e-12)
            both.append(data)
        flags,yes=f['flags'](*both,mo)
        wh=both[1]['h'];yes&=(H[wh-1]>H[wh-6])&(H[wh-1]>H[wh-22])&(both[1]['x'][:,10]==1)
        # Reproduzione sequenziale, ignorando ogni data di rientro futura.
        seen=False
        for i,k in enumerate(month):
            if i==mo[k]:seen=False
            if i in wh[yes]:seen=True
            if not seen and flags['C'][k] and q[i].sum()==1 and q[i,1]<.75:q[i]+=[-.25,.25]
        A(q,e['pp'][g+'_Z_q'])
        for key in ['ids','w']:A(t[g+'_T_'+key],e['pp'][g+'_Z_'+key])
        A(plans(q)['G6B'],plans(e['pp'][g+'_Z_q'])['G6B'])
        result.append(dict(paniere=g,formazioni_H=h.formazioni,note_prima_H=h.note_prima,verifiche_F11=len(s),piani_Z=n,mensili=len(both[0]['h']),settimanali=len(wh),scarti=0))
        if g=='FULL':print(result[-1],flush=True)
    pd.DataFrame(result).to_csv(OUT/'origine.csv',index=False)
    print(pd.DataFrame(result).sum(numeric_only=True))
if __name__=='__main__':check()
