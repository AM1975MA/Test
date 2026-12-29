"""Ripete il test dei fattori OLC38 e il filtro storicità associato a OLC40."""
from riesegui import *
def controlla(file):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp,zipfile.ZipFile(file[38]) as original,zipfile.ZipFile(file['EU_ACC_STORICITA_CHECK_20261103.zip']) as acc:
        temp=Path(temp).resolve()
        for a in (original,acc):a.extractall(temp)
        def run(*cmd):
            env=dict(PATH=os.environ['PATH'],HOME=str(temp),LANG='C.UTF-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',NUMEXPR_NUM_THREADS='1',PYTHONHASHSEED='0')
            subprocess.run([sys.executable,*cmd],cwd=temp,env=env,check=True)
        s='input/OLC38_MINIMAL_EU_SOURCE.zip'
        for n in (40,38):
            a,out,prefix=(acc,'out40','audit') if n==40 else (original,'out38','results')
            if n==40:
                run('build_eu_acc_guarded.py','--archive',s,'--out',out)
                import json
                assert json.loads(a.read('audit/EU_ACC_AUDIT_SUMMARY.json'))==json.loads((temp/out/'EU_ACC_AUDIT_SUMMARY.json').read_bytes())
            else:
                run('src/run_olc38.py','--compact-source',s,'--out',out)
                run('src/verify_olc38.py','--compact-source',s,'--results',out)
            with open(f'esito{n}.csv','w') as fp:
                w=csv.writer(fp);w.writerow(['sigla','tabella','righe','colonne','numeri','fuori_tolleranza','altri_diversi','errore_max'])
                for q in sorted(a.namelist()):
                    if not q.endswith("PROXY_ECONOMIC_MAP_LIMITED.csv") and q.endswith('.csv') and q.startswith(prefix+'/'):
                        w.writerow(['OLC'+str(n),Path(q).name,*misura(pd.read_csv(io.BytesIO(a.read(q))),pd.read_csv(temp/out/Path(q).name))])
if __name__=='__main__':controlla(ingressi(sys.argv[1]))
