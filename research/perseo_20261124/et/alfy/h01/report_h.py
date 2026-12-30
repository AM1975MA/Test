from shared_h import *
import shutil
def report():
    s={k:pd.read_csv(R/(k+'.csv')) for k in ('primary','summary','sizes','sized_pair','timing','focus','robustness')}
    s['primary']=s['primary'].query("family=='threshold_OHLC'")
    s['timing']=s['timing'].query("scope=='all'")
    s['focus']=s['focus'].query("test=='ohlc8' and excluded==2")
    out={k:json.loads(v.to_json(orient='records',double_precision=10)) for k,v in s.items()}
    markup=Path('template.html').read_text().replace('DATA_OBJECT',json.dumps(out,separators=(',',':')))
    (P/'Alfy_Ordini.html').write_text(markup)
    target=s['sizes'].merge(s['summary'][COLS+['rank_ic','icir','hit','edge','n_mom_cost','net_vs_momentum']],on=COLS,validate='m:1')
    target=target.merge(s['primary'][KEY+['n','bp','lo95','hi95','p_holm']].rename(columns={'n':'paired_dates','bp':'pair_500k_minus_1m_bp'}),on=KEY,validate='m:1')
    target=target.merge(s['timing'][COLS+['avg_am','avg_pm']],on=COLS,how='left',validate='m:1')
    target.to_csv(R/'Alfy_Ordini.csv',index=False)
if __name__=='__main__':report()
