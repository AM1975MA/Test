"""Letture retrospettive sui tre cataloghi interi. Nessun deposito prospettico."""
from isolati import *
from registro import spazio,stamp
def write():
 rows=[]
 for m in M:
  ev=dates7(m);inp=np.load(T/f'input_{m}.npz');orig=np.load(T/f'pred_{m}.npz')
  ids=inp['id'][0,:,:2];tit=np.load(W/f'prices_{m}.npz')['tickers']
  v=np.load(WORK/f'iso_{m}.npz');p=np.load(WORK/f'pred_{m}.npz')
  a=np.load(WORK/f'conti_{m}.npz');r=a['nav'][-1];act=a['attivita'][-1,:,:,0]
  t7=np.load(root/f'tempo187/conti_{m}.npz');extra=t7['attivita'][-1,:,:,0];rx=t7['nav'][-1];cal=[]
  dates=a['date'];flag=p['flag'][0];score=p['pred'][0];pr=orig['pred'][0];th=orig['thr']
  for j,(i,row) in enumerate(ev.iterrows()):
   if not row.primario:continue
   k=np.searchsorted(dates,row.lettura);ret=v['ret'][0,j]
   assert dates[k]==row.lettura
   loss=ret[0]<=-.03
   status='persistente' if ret[1]<=-.03 else ('recuperato' if ret[1]>=0 else 'transitorio') if loss else 'sotto soglia'
   u=[flag[ID(z),j] for z in ('R','P','RP','O','C')]
   moves=[('difesa' if b<0 else tit[b-1] if b else 'mantieni') for b in act[:,k]]
   can=spazio(m,stamp(row.pianoAttivo+'T08:00:00+00:00'),stamp(row.lettura+'T08:00:00+00:00'))
   assert can or not extra[:,k].any()
   cal.append([can,*[('difesa' if b<0 else tit[b-1] if b else 'mantieni') for b in extra[:,k]],*(rx[:,k+5]/rx[:,k]-1)])
   rows.append(['retrospettivo',m,row.lettura,row.chiusura,row.pianoAttivo,*tit[ids[i]],pr[i,0],th[i,0],score[j,0],p['rate'][j,0],*score[j,1:],pr[i,1],pr[i,2],th[i,1],*u,*moves,*ret,status,*((r[:,k+5]/r[:,k])-1)])
  for c,riga in zip(cal,rows[-len(cal):]):riga.extend(c)
 cols='stato area lettura chiusura piano primo secondo rischio sogliaR persistenza riferimento valoreDifesa valorePrimo valoreSecondo occasionePrimo occasioneSecondo sogliaO segnaleR segnaleP segnaleRP segnaleO segnaleC'.split()+['modifica_'+k for k in PR]+['minimo_DIN','finale_DIN','tipo']+['rend5_'+k for k in PR]+['calendario7','modifica_O7','modifica_P7','modifica_PO7','rend5_O7','rend5_P7','rend5_PO7']
 pd.DataFrame(rows,columns=cols).to_csv(WORK/'diario_storico.csv',index=False,float_format='%.13g')
if __name__=='__main__':write()
