"""Verifica di antecedenza di date stampate, senza inferire l'orario di conoscenza."""
from coerenza import readfiles,render
import pandas as pd,numpy as np,io,re,gzip,warnings
def allchecks():
 out=[['file','origine','riferimento','precedente','stessa_data','successiva','non_comparabili','prima_successiva']]
 xkeys='known last_maturity ultimoesito ultimo_target ultimo_esito nota_il training_last train_end last_label last_exit last_feature latest_feature latest_train last_end rank_known pair_known last_rank score_date us_score_date ultimo_target last_price conosciuto noto nota known_date latest_label last_close last_train_end last_train known_at max_label_date max_train_date'.split()
 ykeys='date data plan esecuzione execution_date piano cut cutoff asof origin origine'.split()
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  for path,b in readfiles():
   if path.endswith('.gz'):b=gzip.decompress(b)
   if not b.strip():continue
   head=b.split(b'\n',1)[0].decode('utf-8-sig','replace').lower()
   if not any(k in head for k in xkeys) or not any(k in head for k in ykeys):continue
   sep=max(',;|\t',key=head.count)
   try:z=pd.read_csv(io.BytesIO(b),sep=sep,usecols=lambda name:str(name).lower() in (xkeys+ykeys))
   except (ValueError,UnicodeDecodeError):continue
   z.columns=z.columns.str.lower()
   if len(z)<2 or z.columns.duplicated().any():continue
   dt={}
   for k in z.columns:
    if z[k].dtype=='object' and z[k].dropna().astype(str).str.fullmatch(r'20[0-9]{2}-[0-1][0-9]-[0-3][0-9]').all():dt[k]=pd.to_datetime(z[k],errors='coerce')
   for k in xkeys:
    if k not in dt:continue
    for y in ykeys:
     if y not in dt:continue
     a=dt[k];b=dt[y];valid=a.notna()&b.notna()
     if valid.sum()<2:continue
     bad=a>b
     out.append([path,k,y,int((a<b).sum()),int((a==b).sum()),int(bad.sum()),int((~valid).sum()),int(np.flatnonzero(bad)[0])+1 if bad.any() else 0])
     break
 return out
if __name__=='__main__':print(render(allchecks()),end='')
