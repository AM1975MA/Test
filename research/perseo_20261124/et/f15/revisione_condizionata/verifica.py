"""Verifica in ordine temporale del supplemento F15. Non importa i modelli in prova."""
import sys,csv,math
from pathlib import Path
from collections import deque
sys.path.insert(0,str(Path('f15/revisione').resolve()))
from verifica import GR,OB,osserva,calendario,esito,np
assert __debug__
REGOLE='abcdefghijk'
def ricostruisci(h,serie,amp):
    Z,I,H=serie;n=len(h)
    x=np.zeros((n,18));s=np.zeros((n,3))
    y=np.full((n,9),np.nan);media=y.copy();scelta=np.full((n,9),-1)
    p=np.full((n,4,9),np.nan);mse=p.copy()
    pred=y.copy();freq=np.full(n,np.nan);debole=np.zeros(n,bool)
    cron=np.zeros((n,4),int);cron[:,3]=-1
    attesa=deque();err=deque(maxlen=26)
    ammessi=0;deboli=[]
    segnali=np.zeros((n,11),bool)
    for k,j in enumerate(h):
        x[k],s[k]=osserva([v[:j] for v in serie],amp[k])
        debole[k]=I[j-1]/I[j-22]<math.exp(-s[k,1])
        while attesa and attesa[0][0]<=j:
            scadenza,i=attesa.popleft()
            assert i==ammessi and i<k and scadenza-5<=j-5
            y[i]=esito([v[h[i]-15:scadenza-4] for v in serie],s[i])
            if debole[i]:
                deboli.append(i)
                if np.isfinite(p[i]).all():err.append(np.square(y[i]-p[i]))
            ammessi+=1
        attesa.append((j+27,k))
        cron[k,0]=ammessi
        if not debole[k] or ammessi<26:continue
        sale=Z[j-1]>Z[j-6]
        segnali[k,-2:]=[True,not sale]
        cron[k,1]=len(deboli)
        if deboli:cron[k,3]=h[deboli[-1]]+22
        freq[k]=np.sum(y[:ammessi,0])/ammessi
        if len(deboli)<4:continue
        cron[k,2]=len(err)
        u=y[deboli]
        media[k]=u.mean(axis=0)
        tempi=.5**((k-np.asarray(deboli))/26.)
        ds=np.square(x[deboli]-x[k])
        coeff=.5**(ds[:,:15].sum(1)/15.+ds[:,15:].sum(1)/3.)
        p[k,0]=media[k]
        for z,wt in enumerate((tempi,coeff,coeff*tempi),start=1):
            p[k,z]=(wt/wt.sum())@u
        if err:mse[k]=np.sum(err,axis=0)/len(err)
        if len(err)<6:pred[k]=p[k].mean(axis=0)
        else:
            for a in range(9):
                cost=mse[k,:,a]
                win=next(i for i,v in enumerate(cost) if v<=min(cost)+1e-12)
                scelta[k,a]=win;pred[k,a]=p[k,win,a]
        r=pred[k]
        no=(sale and r[3]>=media[k,3]-1.e-12) or (H[j-1]>H[j-6] and r[4]>media[k,4]+1.e-12)
        a=r[2]>=1
        b=a and not no
        c=r[5]>r[6]+.003
        d=2*r[5]>r[6]+.003
        f=2*r[7]>r[8]+.003
        segnali[k,:9]=[a,b,c,d,d and not no,f,f and not no,b,b and r[0]>freq[k]+1.e-12]
    return dict(h=h,x=x,s=s,p=p,pred=pred,base=media,scelta=scelta,mse=mse,n=cron[:,0],
          n_deboli=cron[:,1],nval=cron[:,2],ultimo=cron[:,3],frequenza=freq),segnali

def diario(m,g,days,r,serie,flags,righe):
    attesi=[];effettivi=[]
    for i in np.flatnonzero(flags[:,9]):
        b=r['h'][i]
        fine=b+22
        d=next(righe)
        assert [d[c] for c in ('area','gruppo','giorno')]==[m,g,str(days[b])[:10]]
        assert int(d['t'])==int((days[b].astype('datetime64[M]')-days[0].astype('datetime64[M]')).astype(int))
        assert int(d['apertura'])==b and int(d['fino'])==fine
        for c in ('n','n_deboli','ultimo'):assert int(d[c])==r[c][i]
        assert [int(d[u]) for u in REGOLE]==flags[i].tolist(),(m,g,b,flags[i])
        assert [int(d['scelta_'+o]) for o in OB]==r['scelta'][i].tolist()
        post=[np.nan]*len(OB)
        r5=[np.nan]*3
        if fine<len(days):
            post=esito([v[b-15:fine+1] for v in serie],r['s'][i])
            r5=[v[b+6]/v[b+1]-1 for v in serie]
        attesi.append([*post,*r['pred'][i],*r['base'][i],*r5])
        effettivi.append([float(d[k+'_'+o] or 'nan') for k in ('esito','p','base') for o in OB]
                    +[float(d['r5_'+u] or 'nan') for u in 'ZIH'])
    assert not flags[~flags[:,9]].any()
    np.testing.assert_allclose(effettivi,attesi,atol=2e-12,rtol=0,equal_nan=True)

def esegui(L,B,T,U,O,m):
    tab=[]
    with (U/f'{m}_previsioni.csv').open(newline='') as f:righe=iter(list(csv.DictReader(f)))
    with np.load(L/f'{m}_nav.npz') as l, np.load(B/f'{m}_nav.npz') as b:
        days=l['days'];h=calendario(days)
        np.testing.assert_array_equal(days,b['days'])
        with np.load(T/f'{m}_ampiezza.npz') as db:
            np.testing.assert_array_equal(h,db['h'])
            amp=db['amp']
        for j,g in enumerate(GR):
            pref='lungo_'+g+'_c1_'
            v=(b[pref+'Z'],l[pref+'I'],l[pref+'H'])
            assert all((u>0).all() and np.isfinite(u).all() and len(u)==len(days) for u in v)
            r,flags=ricostruisci(h,v,amp[:,j])
            with np.load(U/f'{m}_{g}_fit.npz') as ref:
                assert set(r)==set(ref.files)
                scarti={}
                for k,calc in r.items():
                    val=ref[k];tag=f'{m} {g} {k}'
                    if calc.dtype.kind in 'biu':np.testing.assert_array_equal(calc,val,err_msg=tag)
                    else:
                        np.testing.assert_allclose(calc,val,atol=2e-12,rtol=0,equal_nan=True,err_msg=tag)
                        scarti['scarto_'+k]=float(np.nanmax(np.abs(calc-val)))
            diario(m,g,days,r,v,flags,righe)
            emesse=r['n_deboli']>=4;sel=r['nval']>=6
            ok=r['ultimo']>=0;margine=(h-r['ultimo'])[ok].min()
            assert margine>=5 and np.all(r['nval']<=26)
            assert np.array_equal(emesse,np.isfinite(r['pred']).all(axis=1))
            assert np.array_equal(sel,(r['scelta']>=0).all(axis=1))
            tab.append(dict(area=m,gruppo=g,revisioni=len(h),avvii_deboli_ammessi=int(flags[:,9].sum()),emesse=emesse.sum(),
                  valutabili=(emesse&(h+22<len(days))).sum(),confronti=sel.sum(),
                  selezioni=sel.sum()*len(OB),memorie_analogiche=(r['scelta']>=2).sum(),
                  margine=margine,prima_stima=str(days[h[emesse][0]])[:10],prima_selezione=str(days[h[sel][0]])[:10],
                  **scarti,difformita=0))
    assert next(righe,None) is None
    with (O/f'cronologia_{m}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tab[0],lineterminator='\n')
        writer.writeheader();writer.writerows(tab)
    print(m,len(tab),'OK',flush=True)
if __name__=='__main__':
    L,B,T,U,O=map(Path,sys.argv[1:6]);O.mkdir(parents=True,exist_ok=True)
    for m in ['TR','USA','EU']:esegui(L,B,T,U,O,m)
