from pathlib import Path
import os,sys
out=Path('W08').resolve()
base=Path('W07').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et188').resolve()))
from conti import *
from broker import _Fill
import model
pred=np.load(base/'archivio_S11.npy')
