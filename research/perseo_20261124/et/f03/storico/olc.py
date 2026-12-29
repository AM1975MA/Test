import base64,zlib,csv,io,os,math,sys,re,subprocess as sp,tempfile,gzip,hashlib
import numpy as np,pandas as pd
refs={
 "OLC114": "1f212eaa061a01278137b1caeb1313e2da85e060",
 "OLC113": "3fb4b44141bfe18cf8dde771a63e0686d400bdec",
 "OLC112": "26f962502db9fa3eb527423720fdea65f7698ee2",
 "OLC111": "26f962502db9fa3eb527423720fdea65f7698ee2",
 "OLC110": "5752452e565037b790a4099c9d5f8de9d5788509",
 "OLC109": "12908133d98dba91d09cdb1a5266a64421d9d075",
 "OLC108": "12908133d98dba91d09cdb1a5266a64421d9d075",
 "OLC106": "f46670a473b9d9ce325593634bc802c7bdfdb505",
 "OLC105": "afe749193629dd1f03a95d4e1e9e6256d3804942",
 "OLC104": "9679022a9eebcd3068bcfc3f4f980fa628014e9a",
 "OLC103": "b936e1f6e6a8f4b8f94f8a613ec742c89d6aac56",
 "OLC102": "b48ea2d0797d13391860c0af7a18c23cb820f4fe",
 "OLC100": "95fa02d94f860691eeb0b448febf1791e1c69a28",
 "OLC99": "b722d706afc503008d8e59d857d8a8b15b89f862",
 "OLC98": "b32f7b843d07e0939f5b6c860e651137442604b9",
 "OLC96": "26f962502db9fa3eb527423720fdea65f7698ee2",
 "OLC95": "26f962502db9fa3eb527423720fdea65f7698ee2",
 "OLC92": "f581102e60caec555bcb92aa23df2f8ff86a4e8b",
 "OLC91": "f581102e60caec555bcb92aa23df2f8ff86a4e8b",
 "OLC76": "a25f278d3295284861ad859cd0cbe3e3ee7666a0",
 "OLC75": "70dc096f699ba24463d12e7de57feb051ef4db0e",
 "OLC74": "6fd79b849c1f399ab2f2b185151a2b88c14dae2b",
 "OLC73": "3594bf27fac06ef2ad7ba437472776f125e52937",
 "OLC72": "4e0b0a86ffceeb4f020f6e282730cf077f72055f",
 "OLC71": "ab8dc2fb297a51eac13fc805eee9aa17fcca1207",
 "OLC70": "f49f5c560d8bf74ba52c314b63b949787cb4492a",
 "OLC69": "fa4650bb7fc2ec4aa2ac124ce8bd280d4099c93f",
 "OLC68": "91098c49df52f800489df8ba1905e8462104e4cb",
 "OLC67": "2e173ecd7b9f0e396241cb54c62a3a8a9e80bf94",
 "OLC66": "8cb8bf90ae0137bb34d04b2069feb7ed16aab87b",
 "OLC65": "0cfaec3bc523feabaaffcd565a9d386a54a97340",
 "OLC64": "7c83ab6a643b183e9fe0131178eb438b5ce687e3",
 "OLC63": "7560fff4cb9fa436e14f57ea5794b8bbb5e867d6",
 "OLC62": "3bfa0b6798ac13ed58e80217d83d9a861c7663aa",
 "OLC61": "bef9c1779fda55beb44232507595786b26cb5adf",
 "OLC60": "c6064ab0a292226d6cefb8051e0c02e40fca82bb",
 "OLC58": "758c673cab698ea7a9458e38d7a8021a8d3fe98d",
 "OLC57": "671ba2113dd454c111eff6d0abe9851168b39e65",
 "OLC56": "ec57515a604a40a2c1b01e9fd011343961087216",
 "OLC55": "b2f113de31347f26d6b30e2a7496e550b709f84d",
 "OLC54": "e8a9815853f4d733de6622bd25e5c03f470f0e62",
 "OLC53": "187a22fc3f9cbbdf44a72c0b3feec4500f418b62",
 "OLC52": "3290d8f91d442749322c577c2266e6deb237c1dc",
 "OLC51": "3290d8f91d442749322c577c2266e6deb237c1dc",
 "OLC47": "3290d8f91d442749322c577c2266e6deb237c1dc",
 "OLC46": "b5e767952adf3d31818cc1eaeb95480407955bce",
 "OLC45": "34fcafb881d9cb9277324fb2812920252f6805b8",
 "OLC44": "40b7833b6f2b2e3d2a44cb97cde51a1a93c8d68a",
 "OLC43": "40b7833b6f2b2e3d2a44cb97cde51a1a93c8d68a",
 "OLC42": "f1b8ba89d612ba803e09276ff5b5a3e09e1a9a96",
 "OLC41": "c229aa89f24d97a6ca438803d0b0c805b586da34",
 "OLC39": "c5f8393d014a425cfcb889f534df6a77bb2387ac",
 "OLC38": "85fbde2d7368a19acfb424c635f401bc2c80d601",
 "OLC37": "545686dbaf3d43646f7f0654cecfa52822511041",
 "OLC36": "e2a461abe336447b6b58d8f47eaafab7c766addc",
 "OLC35": "833d2a7e0df72c44cdbc08c1f52e7c0a2e971556",
 "OLC34": "cee1f339d68b18a65433d4efc9c84a28a9feca6e",
 "OLC33": "8cf230bb2e09ea12a666851aef59057449524400",
 "OLC32": "8cf230bb2e09ea12a666851aef59057449524400",
 "OLC31": "b0eb7b6a4e257b64ec3a13fc068f5f4c3b91ccbe",
 "OLC30": "939a751f314ed83f8c282e505d021ae7516da4d0",
 "OLC29": "5054f5aaa9b91e697778b8484cdb2e6f9c2acfc4",
 "OLC28": "4d5736de6f4015eb9938f917b5566c8c88aaf111",
 "OLC27": "914fc42769be9a173e438279bbe44a112e981e22",
 "OLC26": "0b61c9b4c1a1dd10c53451f20551a2315ea3681c",
 "OLC25": "6957249c82516843ca2b215ded648679f3a5de6a",
 "OLC24": "8f21914edf35e07b3da7a51b0bb3d01533f87e27",
 "OLC23": "b8e33fae7f269f92fff8fb90b9adbffa04828a04",
 "OLC22": "31630be990982847940c2863a32f3275c5376006",
 "OLC21": "e0ce6920d3e9634afdcc27abf330d7209ffaa8a5",
 "OLC20": "6c387fac4c2e544bb9dc90f6622cd94faba6d7c2",
 "OLC19": "0c405bb63432cd338a7db84058a1116b161c952c",
 "OLC18": "adf38a42da93bf4137275da9199df7d90eab53f7",
 "OLC17": "2e715c294067ff52015cf946008d1226290e9a2d",
 "OLC16": "99d6219006df62882cf04ada65db72951fadc419",
 "OLC15": "763387eceee4b7fbf131827f10dee7f608abeb68",
 "OLC14": "6fcc215eeaa9834f5bcf8581e1fa6549a403f5b2",
 "OLC13": "c7e831cab0934ac7e51ce94ee39b47a2cb875526",
 "OLC12": "8709a652eaa5100e1348c738f34abc05b3709901",
 "OLC11": "9180a6d7b0ffefbdac351d0a30d5eb688ecae476",
 "OLC10": "707fd7f4b09e7b71d5140b4143c6dd0cf9e0477a",
 "OLC09": "f3b51eae764de679679a813d42c33e37e6e53cf0",
 "OLC08": "9f17ba1cb10215f4f87fc992a532e426e83c8f1c",
 "OLC07": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC06": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC05": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC04": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC03": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC02": "ad5c66820596ab7855f4dbd098a822aa8191f99a",
 "OLC01": "ad5c66820596ab7855f4dbd098a822aa8191f99a"
}
def allchecks():
 out=[['scheda','revisione','file','formula','confronti','scarti','max_abs']]
 with tempfile.TemporaryDirectory() as d:
  sp.run(['git','clone','-q','--bare','--filter=blob:none','--depth=1','--no-single-branch','https://github.com/AM1975MA/Test.git',d],capture_output=True,check=True,timeout=140)
  def g(*a):return sp.check_output(['git','-C',d,*a]).decode().splitlines()
  heads=sorted(set(refs.values()))
  paths={}
  for h in heads:
   for a in g('ls-tree','-r',h,'research/'):
    meta,path=a.split('\t',1)
    if path.lower().endswith(('.csv','.csv.gz')) and re.search(r'^research/olc\d+',path) and refs.get(path.split('/')[1].split('_')[0].upper())==h:paths.setdefault(path,[h,meta.split()[-1]])
  choice={p:(h,t) for p,(h,t) in paths.items() if re.search('SCORECARD|SUMMARY|METRICS|DAILY|MAIN|ECONOMIC|PRIMARY|CAGR|KEY_RESULTS|CONTROL|STRATEG|ACCOUNT|PAIRED|ANNUAL|MONTHLY|BASKET',os.path.basename(p),re.I) and not re.search(r'(^|/)history/',p)}
  blobs=sorted(set(t for h,t in choice.values()))
  sp.run(['git','-C',d,'fetch','--no-tags','--no-write-fetch-head','--no-recurse-submodules','--stdin','origin'],input=('\n'.join(blobs)+'\n').encode(),capture_output=True,check=True,timeout=100)
  for path,(h,t) in sorted(choice.items()):
   key=path.split('/')[1].split('_')[0].upper()
   raw=sp.check_output(['git','-C',d,'cat-file','blob',t])
   if path.endswith('.gz'):raw=gzip.decompress(raw)
   if not raw.strip():continue
   try:x=pd.read_csv(io.BytesIO(raw),low_memory=False)
   except (ValueError,UnicodeDecodeError):continue
   x.columns=x.columns.str.lower()
   if x.columns.duplicated().any():continue
   def have(k):return all(a in x for a in k.split())
   def v(k):return pd.to_numeric(x[k],errors='coerce').values.astype(float)
   def test(n,a,b,cond=False):
    a,b=np.asarray(a),np.asarray(b)
    good=np.isfinite(a)&np.isfinite(b)
    err=np.abs(a-b)
    if not good.any():return
    n_bad=int(((err>1.e-6+1.e-7*np.abs(a))&good).sum())
    if n_bad and cond:return
    out.append([key,h,path,n,int(good.sum()),n_bad,float('%.5g'%err[good].max())])
   with np.errstate(all='ignore'):
    if have('date k nav_close nav_open cash gross positions'):
     test('NAV chiusura da cassa e posizioni',v('nav_close'),v('cash')+v('gross'),True)
     test('NAV apertura da cassa e posizioni',v('nav_open'),v('cash')+v('gross'),True)
     test('cassa da NAV chiusura e peso',v('cash'),v('nav_close')*(1-v('gross')))
     test('NAV apertura da cassa e peso',v('cash'),v('nav_open')*(1-v('gross')),True)
    if have('cagr annual_log'):test('CAGR da log annuo',v('cagr'),np.expm1(v('annual_log')))
    if have('cagr maxdd_sampled calmar'):
     for c in ('maxdd_sampled','maxdd_close'):test('Calmar da '+c,v('calmar'),v('cagr')/np.abs(v(c)),True)
    if have('wins losses ties n'):test('n da tre conteggi',v('n'),v('wins')+v('losses')+v('ties'))
    if have('reported_cagr recomputed_cagr'):test('confronto tassi',v('reported_cagr'),v('recomputed_cagr'))
    if have('intervals_all complete_intervals truncated_intervals'):test('totale intervalli',v('intervals_all'),v('complete_intervals')+v('truncated_intervals'))
    if have('win_count loss_count tie_count complete_intervals'):test('esiti intervalli',v('complete_intervals'),v('win_count')+v('loss_count')+v('tie_count'))
    if have('n original_invalid_bars invalid_pct'):test('incidenza barre errate',v('invalid_pct'),100*v('original_invalid_bars')/v('n'))
    if have('rmse_bp mse_bp2'):test('RMSE da MSE',v('rmse_bp'),np.sqrt(v('mse_bp2')))
    if have('mean_pp sum_pp months'):test('contributo medio',v('mean_pp'),v('sum_pp')/v('months'))
    if have('n period_return cagr'):test('CAGR a 252',v('cagr'),np.expm1(np.log1p(v('period_return'))*252/v('n')),True)
    if have('days period_return_pct cagr_pct'):test('CAGR a 252',v('cagr_pct'),100*np.expm1(np.log1p(v('period_return_pct')/100)*252/v('days')),True)
    if have('avg_total_gap21 avg_discovery_gap21 avg_ordering_gap21'):test('scomposizione gap',v('avg_total_gap21'),v('avg_discovery_gap21')+v('avg_ordering_gap21'))
    for a,b,c in [('p1_brier','p2_brier','p1_minus_p2_brier'),('p0_brier','p2_brier','p0_minus_p2_brier'),('ridge_rmse_bp','train_mean_rmse_bp','ridge_minus_naive_rmse_bp'),('ridge_rmse_logbp','historical_mean_rmse_logbp','delta_rmse_logbp'),('shortlist_oracle','native','shortlist_avail_gain'),('universe_oracle','native','universe_avail_gain')]:
     if have(a+' '+b+' '+c):test(c,v(c),v(a)-v(b))
 return out
def render(out):
 buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(out);return buf.getvalue()
if __name__=='__main__':print(render(allchecks()),end='')

