from pathlib import Path
import sys, warnings
sys.path.insert(0,'eq12')
from etichette import *
warnings.filterwarnings('ignore', category=RuntimeWarning)
for m in M:mercato(m)
for tag in 'AC':
 B=T/tag
 for f in (Path('esecuzione')/tag).glob('plans*.npz'):
  (B/f.name).symlink_to(f.resolve())
 freno(B,B)
 x=pd.read_csv(B/'freno.csv')
 y=pd.read_csv(O/tag/'freno.csv')
 pd.testing.assert_frame_equal(x,y,atol=1e-10,rtol=1e-10)
 print(tag,'freno verificato')
