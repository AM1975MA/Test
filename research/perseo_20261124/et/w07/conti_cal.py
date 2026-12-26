from pathlib import Path
src=Path('W07/conti.py').read_text().replace("['archivio','csv','stabile','piena']","['mese','doppio']").replace("if case=='archivio' or not s.ordine.all():","if not s.ordine.all():")
src=src.replace('result[m,typ]=zeros0[m,typ]',"result[m,typ]=tuple(x[:1] for x in model.choices(m,typ))")
src=src.replace("b=list(old['labels']).index(k)","b=list(old['labels']).index(k)").replace("buf=(_Fill","saved=old['nav'][-1].copy();buf=(_Fill").replace("old['nav'][-1,b,sc]","saved[b,sc]")
for name in ['risultati','differenze','formazioni','nav.npz','ordini.npz']:src=src.replace("out/'"+name,"out/'cal_"+name)
exec(src)
