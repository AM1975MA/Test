"""Stress diagnostico sulle tre date di EQ12. Esclude le aperture per tutti gli ETF."""
from pathlib import Path
src=Path('eq13/conti.py').read_text()
src=src[:src.index(' for name in')] .replace(' ok=opening',' ok=opening.copy();ok[(days>="2023-12-04")&(days<="2023-12-06")]=False').replace('motore.so','stress.so')
exec(src+"""
 name='P';limits=limitsP
 for label in [tag,tag+'M']+(['CR'] if tag=='C' else []):
  V=dict(np.load(T/(('CM' if label=='CR' else label)+'.npz')))
  schedule=np.isin(np.arange(n),P['ix'] if label=='CR' else V['ix']).astype('u1')
  for b in ([4] if label=='CR' else [1,4]):
   for j in range(91):
    row,nav,f,ac=test(b,j,0,0,n-1,'special')
    row.update(variante=label)
    results.append(row)
    if j==90:np.savez_compressed(O/('anomalia_'+label+str(b)+'.npz'),fills=f,nav=nav[m])
 export(results,'anomale_'+tag)
run('A')
run('C')
""")
