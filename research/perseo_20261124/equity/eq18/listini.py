from fonti import *
from bs4 import BeautifulSoup
import re
def scheda(isin):
 try:
  f=F/(isin+'.html')
  if not f.exists():
   r=requests.get('https://www.justetf.com/uk/etf-profile.html?isin='+isin,timeout=22);r.raise_for_status();f.write_bytes(r.content)
  b=BeautifulSoup(f.read_bytes(),'html.parser')
  for a in b.select('table'):
   if 'Ticker' in a.get_text() and 'Trade Currency' in a.get_text(): print(isin,' '.join(a.stripped_strings)[:690],flush=True)
 except Exception as e:print(isin,e)
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(scheda,cat.loc[sym+['UBUD.DE'],'isin']))
