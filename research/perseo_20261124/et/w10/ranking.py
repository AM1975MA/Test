"""Il processo legge un solo pannello di chiusure locali. Nessun input di risultati esterni."""
import numpy as np,pandas as pd,warnings,hashlib
from scipy.stats import rankdata
from pathlib import Path
warnings.filterwarnings('ignore',category=RuntimeWarning)
R=Path('W03');grid=[.01,.1,1.]
def rank(x):
 z=rankdata(x,nan_policy='omit')
 return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def feature(x):
 r=np.diff(x,axis=0);ok=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
 z=[x[-1]-x[-1-k] for k in (5,21,63,126)]
 z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),np.nanmean(np.minimum(r,0)**2,0)**.5,np.nanmean(r[-63:]>0,0)]
 return ok,np.column_stack([rank(np.where(ok,y,np.nan)) for y in z]),z[2]
