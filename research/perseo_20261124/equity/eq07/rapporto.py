from pathlib import Path
import pandas as pd
import json
root=Path('eq07')
data={k:json.loads(pd.read_csv(root/(k+'.csv')).to_json(orient='records',double_precision=12))
      for k in ['conti','mesi','effetti','differenze','criteri','liquidita','piani','percorso']}
template=(root/'template.html').read_text()
result=template.replace('__PLAN__','https://github.com/AM1975MA/Test/blob/61ec620186c5506e4372d68b362b3e1850ec4d79/research/perseo_20261124/equity/eq07/PIANO.md').replace('__DATA__','https://github.com/AM1975MA/Test/tree/b3fb469cf27b7d953719beb32d623a8bb75bb731/research/perseo_20261124/equity/eq07').replace('__JSON__',json.dumps(data,separators=(',',':'),allow_nan=False))
(root/'Perseo_EQ07.html').write_text(result)
