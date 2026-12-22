"""Sensibilità. Impedisce aumenti dalla prima apertura anche prima di ricevere il nuovo piano."""
from pathlib import Path
src=Path('et197/conto.py').read_text().split("if __name__")[0]
src=src.replace("['grezzo','capienza']","['chiusa']").replace("'volume.csv'","'volume_chiusa.csv'").replace('    V,A,F,I,_=run(j,b,s,first)',"""    if b==s==0:
     limits=np.full(q['O'].shape,1e15)
     for l,(k,h) in enumerate(zip(months[24:-1],months[25:])):
      limits[k:h,:z.cash]=M[j,l]*1.e15
    V,A,F,I,_=run(j,b,s,first)
    assert (F['qty']<=limits[F['day'].astype(int),F['id'].astype(int)]+1e-8).all()""")
exec(compile(src,'et197/conto.py','exec'))
M=np.load(T/'universi.npz')['mask']
main(True)
