from common import *
import fitz,openpyxl,html
from urllib.parse import unquote
def annual(a):
    rows=[]
    for y,k in enumerate(['us2020','us2021','us2022','at1','2024i','at3'],2020):
        group=a[(a.date.dt.year==y)&a.source.eq('iShares')]
        with fitz.open(Q/'web'/k,filetype='pdf') as doc:
            for index,page in enumerate(doc):
                w=page.get_text('words')
                hits=set(group.key)&{v[4] for v in w}
                if not hits:continue
                # Original text extraction used Poppler. Rebuild the relevant rows by coordinates in another parser.
                pts=[]
                for v in w:
                    r=fitz.Rect(v[:4])*page.rotation_matrix
                    pts.append((r.x0,(r.y0+r.y1)/2,r.height,v[4]))
                for x,y0,h,key in pts:
                    if key not in hits:continue
                    cells=[v[3] for v in sorted(pts) if v[0]>x and abs(v[1]-y0)<.42*h]
                    ds=[j for j,t in enumerate(cells) if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{2,4}',t)]
                    if len(ds)!=3:continue
                    t=pd.to_datetime(cells[ds[1]],format='%m/%d/%y' if y==2020 else '%m/%d/%Y')
                    if not ((group.date==t)&(group.key==key)).any():continue
                    val=next((v.strip('$') for v in cells[ds[-1]+1:] if re.fullmatch(r'\$?\d+\.\d+',v)),None)
                    if val:rows.append((key,t,float(val),k,index+1))
    member=set(a.key)
    with open(Q/'web'/'ssgax','rb') as f:
        sheet=openpyxl.load_workbook(f,read_only=True,data_only=True).active
        assert list(next(sheet.values))[3]=='EX-DATE'
        for pos,r in enumerate(sheet.iter_rows(min_row=2,values_only=True),start=2):
            if r[1] not in member:continue
            if not r[3]:continue
            d=pd.Timestamp(r[3])
            if not DAY<=d<=END:continue
            vals=[float(v) for v in r[6:9] if v not in (None,'','-')]
            rows.append((r[1],d,sum(vals),'ssgax',pos))
    return pd.DataFrame(rows,columns=['key','date','checked_amount','evidence','page_or_row'])
def current():
    v=[]
    for path in sorted(W.glob('fund_*')):
        k=path.name[5:]
        t=html.unescape(path.read_text())
        if '"exDate":{"name":"exDate"' not in t:continue
        obj=json.JSONDecoder().raw_decode('{'+t[t.index('"exDate":{"name":"exDate"'):])[0]
        dates=obj['exDate']['formattedValue']
        m=obj['totalDistribution']['formattedValue']
        assert len(dates)==len(m)
        for i,(when,amount) in enumerate(zip(dates,m)):
            dt=pd.to_datetime(when,format='%b %d, %Y')
            if DAY<=dt<=END and amount not in ('-',''):
                breakdown=[obj[col]['formattedValue'][i] for col in ['incomeAmount','longTermCapitalGain','shortTermCapitalGain','returnOnCapital']]
                comp=sum(float(t) for t in breakdown if t not in ('','-'))
                v.append((k,dt,float(amount),comp,float(breakdown[0]) if breakdown[0] not in ('','-') else np.nan))
    p=pd.DataFrame(v,columns=['key','date','page_reported','page_components','page_income'])
    scale=pd.read_csv('scale.csv',parse_dates=['first_new_unit'])
    p=p.merge(scale[['key','factor','first_new_unit']],on='key',how='left',validate='m:1')
    # Undo restatement only for checking the archived issuer amount. In particular MTUM is after END.
    p['unit_check']=p.factor.where(p.date.lt(p.first_new_unit),1.)
    # Total per share takes precedence if components are absent or omit tax-exempt income.
    # Tag a component-only total: table total equals income while a capital gain is listed separately.
    p['component_only']=(p.page_reported-p.page_income).abs().lt(.000001)&(p.page_components>p.page_reported+.000002)
    p['page_check_unit']=p.page_reported.where(~p.component_only,p.page_components)
    p['page_amount']=p.page_check_unit*p.unit_check
    p['post_cutoff_scale']=p.unit_check.ne(1)&p.first_new_unit.gt(END)
    return p
def recent():
    seen=set()
    rows=[]
    for f in [*sorted(W.glob('pay_*')),*sorted(W.glob('retry_pay_*'))]:
        r=sql(f.name)
        if not r:continue
        stmt=json.loads(f.read_text())['sql_query']
        keys=set(re.search(r"IN \((.*?)\)",stmt)[1].strip("'").split("','"))
        seen|=keys
        for row in r:
            assert row['act_symbol'] in keys
            rows.append((row['act_symbol'],row['ex_date'],float(row['amount'])))
    u=pd.DataFrame(rows,columns=['key','date','vendor_update']).drop_duplicates()
    u.date=pd.to_datetime(u.date)
    assert not u.duplicated(['key','date']).any() and u.date.between('2026-01-24',END).all()
    return u,seen
def run():
    setup()
    e=pd.read_parquet(Q/'US_events.parquet')
    s=e[e.key.isin(series())&e.date.between(DAY,END)&(e.amount_vendor.notna()|e.amount_issuer.notna())].copy()
    old=s[s.conflict.eq(True)].copy()
    assert len(old)==83
    x=old.merge(annual(old),how='left',on=['key','date'],validate='1:1')
    refs=pd.read_csv(Q/'WEB_sources.csv').set_index('key')
    x['document']=x.evidence.map(refs.url)
    x['issuer_ok']=(x.amount_issuer-x.checked_amount).abs().lt(1e-8)
    x['multiple_2']=(x.amount_vendor-2*x.amount_issuer).abs().le(.00051)
    x['reviewed_cash']=x.amount_issuer.where(x.issuer_ok)
    x['usable_at_t']=False
    pg=current()
    x=x.merge(pg,on=['key','date'],how='left',validate='1:1')
    x['page_matches']=(x.page_amount-x.amount_issuer).abs().lt(.000006)
    x.loc[x.page_amount.notna()&~x.page_matches,'reviewed_cash']=np.nan
    x.to_csv(P/'cash_83.csv',index=False)
    print(x.loc[x.reviewed_cash.isna(),['key','date','checked_amount','amount_issuer','page_amount']].head(12))
    for k in x.evidence.dropna().unique():
        assert check_hash(Q/'web'/k)==refs.loc[k,'sha256']
    u,seen=recent()
    # Persist a retrospective overlay. It cannot grant real-time permission.
    z=s.merge(pg,on=['key','date'],how='outer',validate='1:1').merge(u,how='outer',on=['key','date'],validate='1:1')
    z=z.merge(x[['key','date','reviewed_cash']],how='left',on=['key','date'],validate='1:1')
    z['issuer']=z.amount_issuer.combine_first(z.page_amount)
    z['market']=z.amount_vendor.combine_first(z.vendor_update)
    z['conflict_new']=((z.issuer-z.market).abs().gt(.001)|((z.amount_vendor-z.vendor_update).abs()>.001))&~z.conflict.eq(True)
    z['unit_or_date_uncertain']=(z.amount_issuer-z.page_amount).abs().gt(.001)
    # For 2026 prefer unadjusted issuer values when no restatement is required.
    z['issuer_basis'] = z.amount_issuer.combine_first(z.page_reported.where(z.unit_check.eq(1)&z.component_only.eq(False)))
    z['research_amount']=z.reviewed_cash.combine_first(z.issuer_basis.combine_first(z.market))
    # Disputed amounts remain separate with original value and rationale. Exact cash for research only.
    z['explicit_components']=z.page_components.notna() & z.unit_check.eq(1)&(z.page_reported-z.page_components).abs().le(.000002)&z.page_components.gt(0)
    hold=z.conflict.eq(True)&z.reviewed_cash.isna()|(z.conflict_new&~z.explicit_components)|z.unit_or_date_uncertain
    z.loc[hold,'research_amount']=np.nan
    z['known_at_decision']=False
    z.to_parquet(P/'USA_cash.parquet',index=False,compression='zstd')
    assert set(z.key)<=set(series())
    assert z.loc[z.conflict.eq(True),'research_amount'].notna().sum()==x.reviewed_cash.notna().sum()
    audit=dict(prior_conflict=len(x),reviewed=int(x.reviewed_cash.notna().sum()),matches_second_parse=int(x.issuer_ok.sum()),matches_product=int(x.page_matches.sum()),scale_checks=z.unit_check.gt(1).sum(),after_cutoff_scale=z.post_cutoff_scale.eq(True).sum(),roughly_double=x.multiple_2.sum(),
        per_issuer=x.groupby('source').size().to_dict(),queries_covered=len(seen),recent_rows=len(u),added_vendor=(z.vendor_update.notna()&z.amount_vendor.isna()).sum(),new_conflict=z.conflict_new.sum(),issuer_override=(z.conflict_new&z.explicit_components).sum(),basis_review=z.unit_or_date_uncertain.sum(),quarantine=hold.sum(),
        available_research=z.research_amount.notna().sum(),certified_for_decision=0)
    js('cash',audit)
if __name__=='__main__':run()
