"""Lettura dei punti fissati sui 210 e dei massimi a posteriori. Nessun riadattamento sui 90."""
from base183 import *
def main():
 h=pd.read_csv(O/'congelato.csv');h=h[h.cut==3].copy()
 v=pd.read_csv(O/'massimi_descrittivi.csv')
 cols=['med','p10','dd90','both']
 for phase in ['scelta','verifica','tutti']:
  x=pd.read_csv(O/f'griglia_{phase}.csv.gz')
  assert len(x)==len(RULES)*len(WS)
  t=x.set_index(['rule','k']);assert t.index.is_unique
  for a in [h,v]:
   u=t.loc[pd.MultiIndex.from_frame(a[['rule','k']])]
   if (a is h and phase=='scelta') or (a is v and phase=='tutti'):
    np.testing.assert_allclose(u[cols].values,a[cols].values,rtol=0.,atol=1.e-11)
   for c in cols:a[c+'_'+phase]=u[c].values
 h=h.drop(columns=cols+['cut','until']);v=v.drop(columns=cols+['cut','until'])
 save(h,'frontiera_fissata.csv');save(v,'frontiera_expost.csv')
 h=h[(h.group.isin(['insieme','A00','B10','S10','UNICA']))&(h.budget.isin([23,24,25,100]))]
 print(h[['group','budget','rule','USA','EU','TR','med_scelta','med_verifica','dd90_verifica','med_tutti','dd90_tutti']].round(5).to_string(index=False))
if __name__=='__main__':main()
