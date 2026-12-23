from pathlib import Path
import pandas as pd,numpy as np,subprocess
R=Path('eq16');T=Path('tmp16')
s=Path('../Perseo_EQ16.html').read_text()
assert s.count('<td>2026*</td>')==1 and '@EXTRA@' not in s
pre="""const target={};global.document={getElementById(id){return target[id]??={value:({universo:'0',mod:'1',rif:'2'})[id],selectedOptions:[{text:'abc'}],add(){}}}};global.Option=function(){};"""
test="""if(!target.r.textContent.includes('0,35'))throw Error(target.r.textContent);let count=0;for(let id in data){for(let i of [1,7,8,9,10])for(let j of [2,3,4,5,11,12]){un.value=id;mod.value=i;ref.value=j;draw();if(target.r.textContent.includes('NaN')||target.tb.innerHTML.split('<tr>').length!==8||target.plot.innerHTML.includes('undefined'))throw Error('dati');count++}}console.log(count);"""
subprocess.run(['node'],input=pre+s.split('<script>')[1].split('</script>')[0]+test,text=True,check=True)
d=pd.read_csv(T/'mesi.csv');a=pd.read_csv(T/'annuali.csv');a=a[a.finestra=='anno']
for k in ['HX','AX','CX','KX','EW','coppia']:
 y=(1+d[k]).groupby([d.id,d.mese.str[:4].astype(int)]).prod()-1
 np.testing.assert_allclose(y.values,a.set_index(['id','anno']).sort_index()[k],atol=1.e-10)
r=a.groupby('id').apply(lambda g:g.HX.corr(g.EW),include_groups=False)
f=pd.read_csv(R/'correlazioni.csv').iloc[0]
assert abs(r[0]-f.catalogo)<1.e-10 and abs(r.drop(0).median()-f.mediana90)<1.e-10
ref=pd.read_csv('eq15/mensili.csv').query("partenza==0 and modello=='X'")
for k in 'HKCA':
 np.testing.assert_allclose(d[d.id==0][k+'X'],ref[ref.ramo==k].rendimento,atol=1.e-11)
assert len(d)==7462 and len(a)==637
x=pd.read_csv(T/'conti_extra.csv');out=[]
for b in 'HC':
 for sc in ['base','congiunto']:
  p=x.query('catena==@b and partenza==0 and scenario==@sc').pivot(index='paniere',columns='regola',values='cagr')
  for aa,h in [('HE','CE'),(b+'S',b)]:
   v=(p[aa]-p[h]).drop(0);out.append([b,sc,aa,h,p.at[0,aa]-p.at[0,h],(v>1e-10).sum(),(v<-1.e-10).sum(),(v.abs()<=1.e-10).sum(),v.mean()])
pd.DataFrame(out,columns='gestione scenario modello riferimento delta_catalogo meglio peggio pari delta_medio'.split()).to_csv(R/'controlli.csv',index=False)
print('OK')
