"""Costruzione dei panieri geografici Perseo dai registri verificati, prima dei segnali."""
from io import BytesIO
from pathlib import Path
import subprocess
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
INPUT = HERE/'fonti'
OUT = HERE/'risultati'
REPO = PROJECT.parents[1]
PARENT = '258ed58f667e210ddc9cfbd32531bf4d48972f79'


def from_git(path):
    data = subprocess.check_output(['git', '-C',str(REPO),'show',f'{PARENT}:{path}'])
    return pd.read_csv(BytesIO(data),keep_default_na=False)


def save(frame, name):
    frame.to_csv(OUT/name,index=False,compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


# La deroga riguarda l'esposizione diretta alla materia prima, non i produttori.
COMMODITIES = set('COMT GLD SLV GSG PPLT CPER DBB DBC PALL BNO DBA IAU USO UNG DBO USL CORN'.split())
LOCAL_BONDS = set('BIL IEF IEI MUB SCHP EDV SHY TLT TIP SHV VGSH VGIT VGLT MBB'.split())
US_SECTOR = set('IHI KBE IYT KRE ITA FDN XBI XLK XLF XLE XLV XLI XLY XLP XLU XLB XRT'.split())
EU_EXTRAS = {'XAD5.DE':'oro fisico','EXXY.DE':'paniere commodity','OD7F.DE':'WTI','OD7L.DE':'gas naturale'}
WORLD = {
    'IE00BK5BQT80':'FTSE All-World','IE00B6R52259':'MSCI ACWI','IE00B4L5Y983':'MSCI World',
    'IE00BF4RFH31':'MSCI World Small Cap','IE00BL25JP72':'MSCI World Momentum',
    'IE00BL25JL35':'MSCI World Quality','IE00BL25JM42':'MSCI World Value',
    'IE00BL25JN58':'MSCI World Minimum Volatility'}
NEW_US = {'KIE':('ASSICURAZIONI','S&P Insurance Select Industry'),
          'XSD':('SEMICONDUTTORI','S&P Semiconductor Select Industry')}


def usa(row):
    t, group = row.ticker, row.category
    if t in COMMODITIES:
        return 'COMMODITY','Materia prima o paniere di contratti su materie prime'
    if t in ('IYR','VNQ'):
        return 'USA','Immobiliare statunitense'
    if group=='C01_US_BROAD_STYLE' and t!='QQQ':
        return 'USA','Indice azionario o di stile con universo statunitense'
    if t in US_SECTOR or t in LOCAL_BONDS:
        return 'USA','Settore USA o debito di emittenti pubblici USA'
    if group in ('C03_DEVELOPED_GLOBAL','C04_EMERGING'):
        return 'ESTERO','Indice internazionale, regionale o paese estero'
    if t=='QQQ' or group=='C02_US_SECTOR_THEME':
        return 'MISTO','Il mandato ammette società estere o quotate USA senza vincolo USA di origine'
    if group=='C05_BONDS_CASH_CREDIT':
        return 'MISTO','Mandato estero o credito/obbligazioni con emittenti esteri ammissibili'
    if group=='C06_REAL_ASSETS':
        return 'MISTO','Azioni globali o immobiliari estere, distinte dalla detenzione della materia prima'
    raise ValueError(f'Titolo privo di decisione: {t}')


def build():
    source = from_git('etf-trader-v3 corrected/fullstack_legacy/data/ETF_UNIVERSE.csv')
    fam = pd.read_csv(PROJECT/'u69/FAMIGLIE.csv',keep_default_na=False)
    broker = from_git('research/perseo_20261124/u64/results/CATALOGO_TR.csv').set_index('isin')
    broker.index.name='isin'
    published = pd.read_csv(INPUT/'tr_italia_isin.csv').set_index('isin')
    assert set(broker.index)==set(published.index) and published.index.is_unique
    eu = pd.read_csv(INPUT/'eu165_tassonomia.csv',keep_default_na=False).set_index('ticker')
    old_tr = pd.read_csv(INPUT/'tr1846_origine.csv.gz',keep_default_na=False).set_index('isin')
    records = []
    def add(market,ticker,symbol,isin,macro,area,theme,decision,origin,detail,world=False):
        records.append(dict(market=market,ticker=ticker,symbol=symbol,isin=isin,macro=macro,
                            esposizione=area,gruppo=theme,world_opportunity=world,ammesso=decision,
                            origine=origin,motivo=detail,pagina_tr=published.at[isin,'pagina_pdf'] if market=='TR' and isin in published.index else ''))
    us_fam=fam[fam.market.eq('USA')].set_index('ticker')
    themes = {}
    for family, tickers in {
        'BANCHE':'KBE KRE','ASSICURAZIONI':'KIE','DIFESA':'PPA ITA','BIOTECH':'IBB XBI',
        'SEMICONDUTTORI':'SOXX SMH XSD','SOFTWARE':'IGV','CYBERSECURITY':'HACK','INTERNET':'FDN',
        'ENERGIA_PULITA':'ICLN','SOLARE':'TAN','MINIERE_ORO':'GDX GDXJ','URANIO_AZIONI':'URA',
        'FORESTALE_AZIONI':'WOOD','IMMOBILIARE':'VNQ IYR RWX RWO','TURCHIA':'TUR',
        'INDICE_AMPIO':'DIA QQQ SPY IVV VTI SCHB SCHX','CREDITO_CORPORATE':'LQD VCIT VCSH',
        'ALTO_RENDIMENTO':'HYG JNK ANGL','OBBLIGAZIONARIO_AGGREGATO':'BND AGG BNDX',
        'DEBITO_EMERGENTE':'EMB','PRESTITI':'BKLN','TECNOLOGIA':'XLK',
        'TITOLI_DI_STATO':'SHY IEI IEF TLT BIL SHV EDV VGSH VGIT VGLT SCHP TIP',
    }.items():
        themes.update(dict.fromkeys(tickers.split(),family))
    sector_isins = {'KBE':'US78464A7972','KRE':'US78464A6982'}
    for row in source[source.usable.eq(1)].itertuples():
        area,why=usa(row)
        theme=themes.get(row.ticker,'')
        add('USA',row.ticker,row.ticker,sector_isins.get(row.ticker,us_fam.at[row.ticker,'isin']),row.category,area,theme,
            area in ('USA','COMMODITY'),'USA149',why)
    for symbol,(theme,idx) in NEW_US.items():
        add('USA',symbol,symbol,{'XSD':'US78464A8624','KIE':'US78464A7899'}[symbol],
            'C02_US_SECTOR_THEME','USA',theme,True,'AGGIUNTO',idx+'; universo S&P Total Market USA')
    eu_fam=fam[fam.market.eq('EU')].set_index('ticker')
    assert set(eu.index)==set(eu_fam.index)
    for t,row in eu.iterrows():
        isin=row['isin']; assert isin==eu_fam.at[t,'isin']
        eligible=row.underlying_scope=='EUROPE'
        sector={'BANKS':'BANCHE','INSURANCE':'ASSICURAZIONI','TECH_EU':'TECNOLOGIA',
                'TECH_US':'TECNOLOGIA','TECH_WORLD':'TECNOLOGIA','SEMICONDUCTORS_WORLD':'SEMICONDUTTORI',
                'BROAD_WORLD_DEVELOPED':'INDICE_AMPIO','BROAD_WORLD_ACWI':'INDICE_AMPIO',
                'BROAD_USA':'INDICE_AMPIO','BROAD_ALL_WORLD':'INDICE_AMPIO','BROAD_EUROPE':'INDICE_AMPIO'
                }.get(row.economic_group,row.economic_group)
        sector={'LIRU.DE':'ASSICURAZIONI','LOGS.DE':'ENERGIA','TELE.PA':'TELECOM','UTI.MI':'UTILITIES'}.get(t,sector)
        if t in ('IUSN.DE','XXSC.DE','SXRJ.DE','SXRD.DE','LGWU.DE','UEFD.DE','ZPRX.DE'):
            sector='SMALL_CAP'
        add('EU',t,t,isin,row.original_macro,row.underlying_exposure,sector,eligible,'EU165',eu_fam.at[t,'family'])
    extra_symbols = dict(zip(broker.symbol,broker.index))
    for symbol,theme in EU_EXTRAS.items():
        isin=extra_symbols[symbol]
        add('EU',symbol,symbol,isin,'COMMODITY','COMMODITY',theme,True,'AGGIUNTO',broker.at[isin,'index'])
    extras = {extra_symbols[s] for s in EU_EXTRAS}
    universe = sorted(set(old_tr.index)|extras)
    for isin in universe:
        original = isin in old_tr.index
        active=isin in published.index and (not original or (old_tr.at[isin,'in_tr'] and old_tr.at[isin,'tradable']))
        if not active:
            old_group={'LU1377382103':'EU_QUALITY','LU2244387887':'EU_GROWTH'}.get(isin,'')
            add('TR',isin,old_tr.at[isin,'symbol'],isin,'TR','NON_CONFERMATO',old_group,False,'TR1846','Assente dall’elenco ufficiale consultato')
            continue
        row=broker.loc[isin]
        assert row.status=='AMMISSIBILE'
        symbol=row.symbol
        label=(row['index']+' '+row.broker_name).lower()
        group=''
        # Per i due gruppi azionari verificare l'indice, evitando titoli di
        # debito delle banche o finanziari generalisti.
        index=row['index'].replace('®','').casefold()
        if ' banks' in index and index.startswith(('stoxx','euro stoxx','s&p 900')):
            group='BANCHE'
        elif 'insurance' in index and index.startswith(('stoxx','euro stoxx')):
            group='ASSICURAZIONI'
        if 'europe' in label and 'quality' in label:
            group='EU_QUALITY'
        elif 'europe' in label and 'growth' in label:
            group='EU_GROWTH'
        if isin in WORLD: group='WORLD_OPPORTUNITY'
        if symbol in EU_EXTRAS: group=EU_EXTRAS[symbol]
        add('TR',isin,symbol,isin,'TR','COMMODITY' if symbol in EU_EXTRAS else 'INTERNAZIONALE',
            group,True,'TR1846' if original else 'AGGIUNTO',row['index'],isin in WORLD)
    result=pd.DataFrame(records)
    assert not result.duplicated(['market','ticker']).any()
    assert set(WORLD)<=set(result.loc[result.world_opportunity,'isin'])
    for market in ('USA','EU','TR'):
        assert {'BANCHE','ASSICURAZIONI'}<=set(result.query('market==@market and ammesso').gruppo)
    assert result.query("market=='USA' and origine=='USA149'").shape[0]==149
    assert result.query("market=='EU' and origine=='EU165'").shape[0]==165
    assert result.query("market=='TR' and origine=='TR1846'").shape[0]==1846
    save(result,'audit_cataloghi.csv.gz')
    save(result[result.ammesso],'panieri_attivi.csv.gz')
    save(result[result.ammesso & (result.world_opportunity|result.gruppo.isin(['BANCHE','ASSICURAZIONI']))],
         'banche_assicurazioni_world.csv')
    return result


if __name__=='__main__':
    build()
