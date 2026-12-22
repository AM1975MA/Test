from pathlib import Path
import pandas as pd
import json
root=Path('eq06')
data={k:json.loads(pd.read_csv(root/(k+'.csv')).to_json(orient='records',double_precision=12))
      for k in ['conti','mesi','differenze','criteri','liquidita','piani']}
template=(root/'template.html').read_text()
result=template.replace('__PLAN__','https://github.com/AM1975MA/Test/blob/87a98bd56f1776669edfeda04d030650b8833de1/research/perseo_20261124/equity/eq06/PIANO.md').replace('__DATA__','https://github.com/AM1975MA/Test/tree/8e05db7311014c10a3f3adb7e06eb5176388d79b/research/perseo_20261124/equity/eq06').replace('__DATA_JSON__',json.dumps(data,separators=(',',':'),allow_nan=False))
(root/'Perseo_EQ06.html').write_text(result)
