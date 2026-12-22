"""Diagnosi successiva all'esito di Q. Congela l'ultimo controllo valido durante lacune generali."""
from pathlib import Path
src=Path('et198/conto.py').read_text().split("if __name__")[0]
src=src.replace('if not good[h-1]:continue','assert good[:h].sum()>=60').replace("if not adaptive:np.savez_compressed(T/'limiti.npz'","if not adaptive:np.savez_compressed(T/'limiti_diag.npz'").replace("['A','L','Q','S']","['Qd','Sd']").replace("name=='S'","name=='Sd'").replace("'tagli198.csv'","'tagli_diag.csv'").replace("'cambi.csv'","'cambi_diag.csv'").replace("T/'motore.so'","T/'diag.so'")
exec(compile(src,'et198/conto.py','exec'))
main(False)
