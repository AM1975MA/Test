"""Sensibilità ex post. Non si può conoscere il volume della giornata all'apertura."""
from pathlib import Path
src=Path('eq14/conti.py').read_text().split("if __name__")[0]
src=src.replace("for j in groups:","for j in [90]:").replace("save('P',label","save('VOL',label")
src=src.replace('env=globals().copy();exec(code,env)',"""code=code.replace("ok=opening","ok=opening & (volume>0)").replace("np.where(ok,op,np.nan)","np.where(opening,op,np.nan)")
 env=globals().copy();exec(code,env)""")
exec(src)
d=prudente()
assert (d.volume_zero==0).all()
d.to_csv(R/('Volauto.csv' if auto else 'Volbase.csv'),index=False,float_format='%.12g')
