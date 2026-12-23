import origine as mod
from origine import *
def check(m):
 T0=Path('tmp12');target=T0/'taglio19';target.mkdir(exist_ok=True)
 mod.T=target
 cut='2021-06-30'
 for k,v in mod.p.items():
  g=v[v.signal_date<=cut].copy()
  for h in [21,42,63]:
   mask=g['exit_date_'+str(h)]>cut
   g.loc[mask,['target_rank_'+str(h),'fwd_ret_'+str(h)]]=np.nan
  mod.p[k]=g
 task((m,2021))
 f='U19_'+m+'_2021.csv.gz'
 a=pd.read_csv(target/f);b=pd.read_csv(T0/f)
 b=b[b.signal_date<=cut].reset_index(drop=True)
 pd.testing.assert_frame_equal(a,b,check_exact=True)
 return [m,cut,len(a),0]
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool:a=pool.map(check,u.MKT)
 pd.DataFrame(a,columns='area taglio previsioni scarti'.split()).to_csv('eq12/verifica19.csv',index=False)
