from core_i import *
def export():
 def records(name,columns):
  a=pd.read_csv(R/(name+'.csv'))
  return json.loads(a[columns.split()].to_json(orient='records',double_precision=7))
 db={}
 for key in ['','screen_']:
  db[key]=dict(
    sig=records(key+'signal','market view H mean n t icir hit joint sector vol cluster between_cluster signal_vol'),
    ref=records(key+'reference','market view H n complete n_ohlc8 edge covered_edge variable_cost net_edge n_mom_cost net_vs_momentum paid_lo paid_hi paid_t pre_t mom_t'),
    v=records(key+'comparison','market view H variant edge covered net_edge net_10k delta delta_net pair_n pair_cost net_vs_momentum'),
    dec=records(key+'deciles','market view H decile edge'),
    time=records(key+'timing','market view H sample measure tickets matched names dates open_morning later change'),
    audit=records(key+'audit','market view H n_sched vol_top vol_pool vol_pct missing rows top_missing top_flag top_unknown top_rows first last'),
    det=records(key+'details','market view H rotation zero break_even_spread match match_t match_net net_absolute universe_cost_dates'),
    yr=records(key+'periods','market view H year covered pre net spread'),
    theme=records(key+'themes','market view H label share post pre cost'))
 db['flex']=records('flex','panel market view H period top_n top_net compared old_n unlocked gross_vs_mom net_vs_mom net_t original_dates extra_dates')
 db['missing']=records('missing_cost','panel market view H model missing has_cash max_window')
 db['bridge']=records('usa_bridge','view H case period vs_mom_all matched vs_mom_dates vs_mom_covered spread_gap vs_mom_net paid_pool_all')
 html=Path('template.html').read_text().replace('___DATA___',json.dumps(db,ensure_ascii=False,separators=(',',':')))
 (R/'Alfy_01I.html').write_text(html)
if __name__=='__main__':export()
