"""Varia solo il paniere sotto esame, fermi gli altri due nello stesso gruppo."""
import conti as C
from conti import *
# Stessa funzione. Cambia la cartella di uscita, mantenendo le scelte base per il controllo.
fn=inspect.getsource(back).replace("path=W/'ris'/group","path=W/'isolato'/group")
fn=fn.replace("for field,x in zip(['ids','w','mode','br','cap','shock'],lib):out['target_'+field]=x","out['target_S11']=lib[0][-1]")
fn=fn.replace('np.savez_compressed(path,**out)',"np.savez_compressed(path,**{k:v for k,v in out.items() if not k.startswith('R') and not k.startswith(('H_E','H_U'))})")
exec(fn)
def one(job):
 g,tag=job;now=time.time()
 D=W/'isolato'/g;D.mkdir(exist_ok=True,parents=True)
 dest=D/(tag+'.csv')
 if dest.exists():return
 r=W/'ris'/g
 while not (r/(tag+'.csv')).exists():
  if time.time()-now>360:raise ValueError((g,tag))
  time.sleep(2)
 mask=np.load(r/('s11_'+tag+'.npy'))[:,:12]
 ref=np.load(r/'s11_B.npy')[:,:12]
 rows=[]
 for m in M:
  with np.load(W/'piani'/g/(m+'_'+tag+'.npz')) as z:pp={m:{k:z[k] for k in z.files}}
  def provide(m,typ):return pp[m][typ],pp[m][typ+'_mode']
  # Ogni riga di training deriva solo dal rispettivo mercato.
  both=ref.copy();here=ref[:,11]==M.index(m)
  assert np.array_equal(ref[:,9:],mask[:,9:])
  both[here]=mask[here]
  pred=model.from_pairs(both)
  row=back(g,tag,m,pp,pred,provide)
  if (g,tag,m)==('FULL','X123','TR'):
   old=root/'W18/privato/esclusioni/W17/privato/T123'
   np.testing.assert_allclose(pred,np.load(old/'s11.npy'),atol=1.e-10,rtol=0)
   with np.load(old/'TR_conti.npz') as prev, np.load(D/'TR_X123.npz') as new,np.load(old/'TR_fisso.npz') as fix:
    for label in ('G','M','L'):
     for suf in ('','_ord'):
      np.testing.assert_array_equal(prev[label+suf],new[label+suf])
      np.testing.assert_array_equal(fix[label+suf],new[label+'0'+suf])
    sc=pd.read_csv(old/'scelte.csv').query("area=='TR' and selettore=='graduale'")
    assert sc.strategia.tolist()==[keys[x] for x in new['ch'][0]]
   print('T123 identico a W18, tre coppie di NAV e ordini, S11 e 34 scelte',flush=True)
  rows.extend(row)
 df=pd.DataFrame(rows,columns='gruppo area scenario metodo CAGR saldo maxDD Sharpe ordini stop costi erroreNAV cassaMin anno24 anno25 anno26'.split())
 df.to_csv(dest,index=False,float_format='%.14g')
 print(g,tag,round(time.time()-now,3),flush=True)
if __name__=='__main__':
 C.raw={m:pre(m) for m in M}
 print('pronto',flush=True)
 one(('FULL','X123'))
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  list(pool.imap_unordered(one,[(g,t) for t in tags if t!='B' for g in groups]))

