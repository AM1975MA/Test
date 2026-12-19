import pandas as pd
def classify(m,names):
 p=pd.read_csv('inspect/inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz').query('market==@m').set_index('ticker')
 groups={'finance':'BANCHE ASSICURAZIONI FINANCIAL_SERVICES','tech':'TECNOLOGIA SEMICONDUTTORI INTERNET','real_estate':'IMMOBILIARE EU_REIT_PROPERTY','materials':'BASIC_RESOURCES CHEMICALS MATERIALS','health':'HEALTH_CARE BIOTECH','industrials':'INDUSTRIALS DIFESA CONSTRUCTION','consumer':'AUTO RETAIL TRAVEL_LEISURE','staples':'FOOD_BEVERAGE CONSUMER_STAPLES HOUSEHOLD_GOODS','energy':'ENERGIA ENERGY','communication':'TELECOM MEDIA','utilities':'UTILITIES'}
 return p.gruppo.reindex(names).map({s:k for k,v in groups.items() for s in v.split()}).fillna('-').to_numpy()
