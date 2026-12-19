import sys
sys.path.insert(0,'et154')
from panel154 import *
Z=Path('et155')
rules=['grad','halve','exclude']
def save(df,n):df.to_csv(Z/(n+'.csv'),index=False,float_format='%.15g')
