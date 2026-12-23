"""Verifica aggiuntiva con capitale nuovo alla prima apertura del 2022."""
from pathlib import Path
src=Path('eq14/conti.py').read_text().split("if __name__")[0]
src=src.replace("for j in groups:","for j in [90]:").replace("test(b,j,s,0,n-1","test(b,j,s,int(m[24]),n-1").replace("rr=nav[m[1:]]/nav[m[:-1]]","rr=nav[m[25:]]/nav[m[24:-1]]").replace("save('P',label","save('IT',label")
exec(src)
prudente().to_csv(R/('Italia'+('auto' if auto else 'base')+'.csv'),index=False,float_format='%.12g')
