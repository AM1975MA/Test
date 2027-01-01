from pathlib import Path
import pandas as pd,json,sys
D=Path(__file__).parent
sets={'conti':'area scenario metodo scelte saldo vsZ vsI n_ord ord_pct n_forti forti_pct persi sotto10 min_forte_pp n5 oltre5_pct persi5 top3_pct dd_pct stallo ordini spese tot_ord_pct tot_forti_pct',
      'mesi':'area scenario metodo mese azione attivo forte Z5 nav r_pct vsZ_pp','scelte':'area mese azione ok F p P vetoP valore_pb delta dopo5',
      'tenuta':'area scenario metodo n sopraZ entrambi ordinari forti stretto','omissioni':'area metodo tipo rimossi saldo effetto_eur','effetti':'area metodo scenario mese delta_mese_pb extra_commissioni_mese_eur effetto_finale'}
data={}
for k,v in sets.items():
 x=pd.read_csv(D/'out'/(k+'.csv'))[v.split()];data[k]=[list(x.columns),json.loads(x.round(6).to_json(orient='values'))]
Path(sys.argv[1]).write_text((D/'pagina.html').read_text().replace('___DATA___',json.dumps(data,allow_nan=False,separators=(',',':'))))
