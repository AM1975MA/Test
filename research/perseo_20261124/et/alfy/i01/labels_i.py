from core_i import *
import re
rules=[
 ('blockchain',r'crypto|bitcoin|blockchain|block chain|transformational data sharing|vaneck digital transformation|digital assets?|ethereum|web\s?3|metaverse.*digital'),
 ('semis',r'semiconduc|semi-conduc|chipmakers|chip manufacturers'),
 ('gold',r'\bgold\b|precious metal|silver|platinum|palladium|edelmetall'),
 ('energy',r'energy|clean power|hydrogen|renewable|n[uü]clear|uranium|oil\b|natural gas|solar|lng\b|fossil fuel|wind power|exploration.*production|pipeline|midstream'),
 ('bonds',r'\bbond|bonds\b|treasur|fixed income|maturity|coupon|corporate|credit\b|municipal|mortgage|preferred|high yield|investment grade|t-bill|\btips\b|aggregate|income securit|floating rate|debt|govt|government|loan\b|securitized|eb\.?rex|geldmarkt|money market'),
 ('materials',r'materials|mining|miners|steel|lithium|copper|rare earth|metals|forestry|timber|agribusin|agriculture|commodit'),
 ('real_estate',r'real estate|property|\breit|immobilien|home construction|homebuilder'),
 ('health',r'health|biotech|genom|medic|pharma|oncology|vaccine|immuno|longevity'),
 ('financials',r'financial|bank|insurance|capital markets|broker|fintech|investment service'),
 ('utilities',r'utilit|water\b|infrastructure'),
 ('communications',r'communication|social media|telecom|interactive media'),
 ('industry',r'industria|defen[cs]e|aerospace|airline|transport|shipping|construction|manufactur|logistics|aviation'),
 ('technology',r'technolog|cyber|digit|software|comput|automation|artificial intel|robot|innovation|cloud|internet|electric vehicle|autonomous|mobility|battery|future of|evolution|gaming|e-sports|big data|next gen|disrupt|machine learn|\bai\b|data center'),
 ('consumer',r'consumer|staples|discretionary|luxury|tourism|travel|leisure|retail|restaurant|food|cannabis|marijuana|sport|e.commerce'),
 ('options',r'options?|buywrite|buffer|hedged equity|covered call|premium income|collar|putwrite|downside|defined outcome'),
 ('multi',r'multi.asset|tactical|balanced|allocat|rotation|managed futures|absolute return|hedge fund|target risk'),
 ('dividend_value',r'dividend|value\b|quality|low vol|minimum vol|low risk|high income'),
 ('size_growth',r'small cap|small.cap|mid.cap|mid cap|growth|momentum|micro.cap|mega cap|nasdaq.?(?:100|next)'),
 ('geographic',r'europe|emerging|china|asia|developed|ex.us|japan|india|africa|international|korea|brazil|australia|taiwan|taiwan|turkey|canada|vietnam|latin america|mexico|country|eurozone|germany|france|italy|spain|dax\b|ftse 100'),
 ('broad',r's\s*&\s*p|s&p|standard.*poor|russell|world|msci|stoxx|us equity|u.s. equity|nasdaq|esg|all.cap|global equity|total market|large cap|united states|sustainable|equities|dow jones|usa\b|all.world|1000|500\b')
]
risk=r'(?i)inverse|(?:\b[123](?:\.5)?\s*x\b)|\b[23]x|\bx[23]\b|daily bull|daily bear|leverag|ultrapro|\bshort\s+(?:s&p|msci|dax|nasdaq|russell|euro stoxx)|bearish|minus [12]x'
def label(n):
 n=re.sub(r'(?i)ex[- ]energy|fossil fuel free|ex fossil fuel','exclusions',n)
 for k,pat in rules:
  if re.search(pat,n,re.I):return k
 return 'other' if n else 'unknown'
def attach(frame,market):
 us=market=='USA'
 if us:
  u=pd.read_parquet(P/'sec_reports.parquet').sort_values(['FILING_DATE','ACCESSION_NUMBER'])
  u=u[u.FUND_TICKER_SYMBOL.isin(frame.asset)].copy()
  assert u.groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique().max()==1
  u=u.rename(columns={'FUND_TICKER_SYMBOL':'asset','FUND_NAME':'name','usable_after':'known'})
  u['origin']=u.FILING_DATE
  u['sec_flag']=u.IS_MULTI_INVERSE_INDEX.eq('Y')
  assert not u.sec_flag.any()
  u['disagree']=u.groupby(['asset','known']).name.transform('nunique')>1
  u=u.drop_duplicates(['asset','known'],keep='last')
 else:
  u=pd.read_parquet(G/'private/db.parquet').rename(columns={'key':'asset'})
  u=u[u.asset.isin(frame.asset)].copy()
  u['origin']=u.period_end.dt.to_period('M').dt.to_timestamp('M')
  u['known']=u.origin+pd.Timedelta(days=32)
  u['disagree']=u.conflict
  u['eur']=u.currency.eq('EUR')
  u=u.sort_values('eur').drop_duplicates(['asset','known'],keep='last')
  u['sec_flag']=False
 u['risk']=u.name.str.contains(risk,na=False)|u.sec_flag
 u.loc[u.disagree,'name']=''
 lookup={n:label(str(n)) for n in u.name.unique()}
 u['sector']=u.name.map(lookup)
 frame=frame.copy();frame['_row']=np.arange(len(frame))
 a=pd.merge_asof(frame.sort_values('date'),u[['asset','name','known','origin','sector','risk','disagree']].sort_values('known'),by='asset',left_on='date',right_on='known',direction='backward')
 a=a.sort_values('_row').drop(columns='_row').reset_index(drop=True)
 a['age']=(a.date-a.origin).dt.days
 assert a.known.le(a.date).all() and (a.age.ge(1 if us else 32)).all()
 if not us:assert a.age.le(100).all()
 a['stale']=a.age.gt(550 if us else 100)
 a.loc[a.stale,'sector']='unknown'
 assert not a.risk.any(),a.loc[a.risk,'name'].unique()
 return a
if __name__=='__main__':
 ready()
 out=[]
 for m in M:
  f=pd.read_parquet(G/('private/'+m+'_features.parquet'),columns=['asset','sid','date','sd21','negative_estimate','adv21'])
  f.asset=f.asset.astype(str)
  z=pd.read_parquet(G/('private/1000000/'+m+'_validation.parquet'))
  z.asset=z.asset.astype(str)
  z=z.merge(f,on=['asset','sid'],how='left',validate='m:1',suffixes=['','_feature'])
  np.testing.assert_allclose(z.adv21,z.adv21_feature)
  a=attach(z,m)
  a['market']=m
  a.to_parquet(P/(m+'_named.parquet'),index=False,compression='zstd')
  g=a.groupby(['market','view','H','sector']).agg(rows=('asset','size'),assets=('asset','nunique'),stale=('stale','sum'),ambiguous=('disagree','sum'),leverage_alert=('risk','sum'),min_age=('age','min'),max_age=('age','max')).reset_index()
  out.append(g)
  print(m,len(a),a.risk.sum(),a.disagree.sum(),a.stale.sum(),a.sector.value_counts().head(5).to_dict(),flush=True)
 pd.concat(out).to_csv(R/'names.csv',index=False)
