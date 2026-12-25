from pathlib import Path
src=Path('et209/motore.py').read_text()
def mod(a,b):
 global src
 assert src.count(a)==1
 src=src.replace(a,b)
mod("m='TR'","m=os.environ['AREA']")
mod("def run(ix,pairs,sc='base',end=None,style='U',scale=None):","def run(ix,pairs,sc='base',end=None,style='U',scale=None,raw=None):")
mod("    if plain:\n","""    if raw is not None:
        ids,w,mode=raw;mode=mode[:n]
        w=np.ascontiguousarray(w[:n]*scale[:n,None])
    elif plain:
""")
mod("    return nav,f,rec","    return nav,f,rec,np.r_[0.,invested/nav[1:]]")
Path('W05/motore.py').write_text(src)