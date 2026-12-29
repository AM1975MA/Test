"""Esecuzione locale degli originali verificati, con i rispettivi ingressi congelati."""
import hashlib,sys,subprocess,tempfile,os,csv,zipfile,io,re
from pathlib import Path
import numpy as np,pandas as pd
def ingressi(radice):
    file={}
    with open(Path(__file__).with_name('impronte.csv')) as fp:
        for i in csv.DictReader(fp):
            a=next(Path(radice).resolve().rglob(i['nome']),None)
            if a is None:continue
            if hashlib.sha256(a.read_bytes()).hexdigest()!=i['SHA256']:raise ValueError(a.name)
            k=re.match('OLC([0-9]+)_',a.name)
            file[int(k.group(1)) if k else a.name]=a
    return file
def misura(x,y):
    if list(x)!=list(y) or x.shape!=y.shape:return (len(x),len(x.columns),-1,-1,-1,-1)
    num=err=txt=0; mx=0.
    for col in x:
        a,b=x[col],y[col]
        if all(pd.api.types.is_numeric_dtype(c) for c in (a,b)):
            u,v=a.to_numpy(dtype=float),b.to_numpy(dtype=float)
            num+=int((~np.isnan(u)).sum())
            err+=int((~np.isclose(u,v,atol=1e-8,rtol=1e-8,equal_nan=True)).sum())
            j=np.isfinite(u)&np.isfinite(v)
            mx=max(mx,np.max(np.abs(u[j]-v[j]),initial=0))
        else:
            txt+=int((~(a.eq(b)|(a.isna()&b.isna()))).sum())
    return (len(x),len(x.columns),num,err,txt,mx)
def avvia(file,n):
    print(n,flush=True)
    assert n in {77,78,79,81,82,83,84,85,86,87,88,89,90,106,107}
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp,zipfile.ZipFile(file[n]) as z:
        temp=Path(temp).resolve()
        z.extractall(temp)
        nome={106:'replay_diagnostics.py',107:'OLC107/src/run.py',89:'run_olc89_audit.py'}.get(n,f'run_olc{n}.py')
        py=next(temp.rglob(nome));base=(py.parent.parent if n==107 else py.parent)
        old={p:p.stat().st_mtime_ns for p in (base/'results').rglob('*') if p.is_file()}
        extra={79:['diagnostic_short_sign'],81:['extra_diagnostics'],84:['forensic_native_counterfactual','run_forensic_followup'],85:['forensic_olc85'],86:['run_olc86_forensic_followup','run_olc86_tail_bin_followup']}.get(n,[])
        if n==87:
            assert file[81].parent==file[86].parent
            py.write_text(py.read_text().replace('/mnt/data/',str(file[81].parent)+'/'))
        env=dict(PATH=os.environ['PATH'],HOME=str(temp),LANG='C.UTF-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',NUMEXPR_NUM_THREADS='1',PYTHONHASHSEED='0')
        with open(f'trace{n}.log','w') as log:
            for src in [py]+[base/(x+'.py') for x in extra]:
                print('Eseguo',src.name,file=log,flush=True)
                ret=subprocess.run([sys.executable,str(src)]+([str(base)] if n==107 else (['--source','source','--out','results'] if n==106 else [])),cwd=base,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=3000)
                if ret.returncode:
                    ret.check_returncode()
        with open(f'esito{n}.csv','w') as out:
            w=csv.writer(out);w.writerow(['sigla','tabella','righe','colonne','numeri','fuori_tolleranza','altri_diversi','errore_max'])
            for p,t in sorted(old.items()):
                if p.stat().st_mtime_ns==t or not p.name.endswith(('.csv','.csv.gz')):continue
                try:
                    opts=dict(compression='gzip' if p.suffix=='.gz' else None,low_memory=False)
                    x=pd.read_csv(io.BytesIO(z.read(str(p.relative_to(temp)))),**opts); y=pd.read_csv(p,**opts)
                except pd.errors.EmptyDataError:
                    if not p.read_bytes().strip() and not z.read(str(p.relative_to(temp))).strip():continue
                    raise
                w.writerow(['OLC'+str(n),str(p.relative_to(base/'results')),*misura(x,y)])
if __name__=='__main__':
    file=ingressi(sys.argv[1])
    for n in sys.argv[2:]:avvia(file,int(n))
