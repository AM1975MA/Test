from fonti import *
import zipfile,io
def fx():
 f=F/'bce.csv'
 if not f.exists():
  r=requests.get('https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip',timeout=24);r.raise_for_status()
  z=zipfile.ZipFile(io.BytesIO(r.content));f.write_bytes(z.read(z.namelist()[0]))
if __name__=='__main__':
 pool=['MDX.PA','MDX.MI','UBUD.DE','UBUD.L','EMUD.L','MD4X.MC','MD4X.BE','MD4X.MU','MD4X.SG','MD4X.DU','MD4X.HM','MD4X.HA','MD4X.VI','MD4X.SW']+[s[:-3]+'.L' for s in sym[2:]]
 for s in pool:sources[s+'.json']=sources['EMNE.L.json'].replace('EMNE.L',s)
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,[s+'.json' for s in pool]))
 fx()
