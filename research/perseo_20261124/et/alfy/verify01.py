"""Regenerate corroborating evidence; read only the validated private archives.
Alfy 01 checks are separate from the exact code frozen at ALFY-00.
"""
from audit01 import *
import csv
from src.data import SCHEMA
from scipy.special import stdtr
EX={'.DE':'XETR','.PA':'XPAR','.MI':'XMIL','.BR':'XBRU','.MC':'XMAD','.AS':'XAMS'}

def calendar_check(dt,w,m):
    venue=(w.symbol.str[-3:].map(EX) if m!='USA' else pd.Series('XNYS',index=w.index))
    assert venue.notna().all()
    results=[]
    for mic,n in venue.value_counts().items():
        cal=calendar(mic)
        for h in [5,21]:
            b=dt[:-(h+1)]
            i=cal.get_indexer(b)
            valid=(i>=0)&(i+1+h<len(cal))
            pos=i[valid]
            results.append(dict(market=m,reference=mic,instruments=n,H=h,
              panel_only=join_date(dt.difference(cal)),ref_only=join_date(cal.difference(dt)),
              common_decisions=int(valid.sum()),entry_mismatch=int((dt[1:-h][valid]!=cal[pos+1]).sum()),
              exit_mismatch=int((dt[h+1:][valid]!=cal[pos+1+h]).sum())))
    return results

def verify(base):
    eq,orig,cat,new,olc,usa,eu=load_archives(base)
    assert (R/'01_archivi.csv').is_file()
    g=pd.read_csv(R/'00_seeds.csv')
    for row in pd.read_csv(R/'00_tests.csv').itertuples():
        y=g[(g.model==row.model)&(g.H==row.H)][row.metric]
        z=y.mean()*np.sqrt(len(y))/y.std()
        assert np.allclose([z,2*stdtr(99,-abs(z))],[row.t,row.p],atol=1e-12)
    w=pd.read_csv(cat.open('W17/privato/universo.csv'))
    audit=pd.read_csv(R/'01_audit.csv').set_index('universe')
    xtra=json.loads((R/'01_dettagli.json').read_text())
    rr=pd.read_csv(eq.open('controlli/variazioni.csv'),parse_dates=['data','dopo'])
    rr=rr[rr.data.between(START,END)&(rr.dopo>rr.data)]
    assert len(rr)==xtra['anchor_rows'] and len(rr.drop_duplicates(['isin','data']))==xtra['anchor_unique']
    verified={}
    cal=[];risk=[];status=[]
    for m in ['TR','USA','EU']:
        w0=w[w.market==m]
        a=readnp(eq,f'pannelli/{m}.npz')
        d=pd.DatetimeIndex(a['dates'])
        keep=(d>=START)&(d<=END)
        d=d[keep]
        cal+=calendar_check(d,w0,m)
        vr=rr[rr.area==m]
        assert len(vr)==audit.at[m,'later_anchor']
        totals=pd.read_parquet(PRIV/f'{m}_qualita.parquet').drop(columns=['listing','universe']).sum()
        daily=pd.read_csv(R/f'01_{m}_giorni.csv')
        for k in totals.index:
            assert audit.at[m,k]==totals[k]==daily[k].sum()
        o,h,l,c,v=[a[k][keep] for k in fields]
        valid=np.isfinite(o+h+l+c)&(np.minimum.reduce([o,h,l,c])>0)
        hi=np.maximum(o,c);lo=np.minimum(o,c)
        err=np.maximum(hi/h-1,1-lo/l)
        r=dict(market=m,strict=int((valid&(err>0)).sum()),
               more_1bp=int((valid&(err>.0001)).sum()),more_100bp=int((valid&(err>.01)).sum()),
               upper_violations=int((valid&(hi>h)).sum()),lower_violations=int((valid&(lo<l)).sum()))
        assert r['strict']==totals.invalid_envelope
        risk.append(r)
        # Actual fields present, including auxiliary catalog data. First and last prices
        # and a static admission flag never imply time-stamped membership.
        observed=set(a)|set(w.columns)
        if m=='TR':
            meta=pd.read_csv(orig.open('Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv'))
            meta=meta[meta['isin'].isin(w0['isin'])]
            assert set(meta['isin'])==set(w0['isin'])
            observed|=set(meta.columns)|{'cash_dividend','split_ratio','observed'}
            verified['TR_metadata_source']=meta.meta_source.value_counts().to_dict()
            verified['TR_strategy_tags']=meta.strategies.value_counts().to_dict()
        observed.discard('status') # status of static snapshot, not per-date trading status
        observed.update({'date','ticker','universe'})
        blockers={'is_member':'membership_history','known_at':'publication_versions',
                  'status':'historical_status_and_delistings',
                  'is_leveraged_or_inverse':'leverage_history'}
        missing=[why for key,why in blockers.items() if key not in observed]
        if len(vr): missing.append('later_anchor_in_adjustments')
        if m!='TR' and 'cash_dividend' not in observed: missing.append('missing_events_in_panel')
        if len(w0)==0 or not w0['isin'].notna().all(): missing.append('incomplete_identifiers')
        if not missing: raise RuntimeError('new dataset needs dedicated certification')
        status.append(dict(market=m,eligible_records=0,pass_gate=not missing,
                     reasons=missing,source_fields=sorted(observed)))
        del a,o,h,l,c,v,valid,err
    pd.DataFrame(cal).to_csv(R/'01_calendari.csv',index=False)
    pd.DataFrame(risk).to_csv(R/'01_geometria.csv',index=False)
    # Independent calculation of the TR effect via rolling integer violation counts.
    ax=readnp(eq,'conto_TR/assi.npz')
    days=pd.DatetimeIndex(ax['dates'])
    names=pd.Index(ax['names'])
    raw=readnp(eq,'conto_TR/barre.npz')['raw']
    oo,ll,hh,cc,v,dv,sp,obs=np.moveaxis(raw,2,0)
    valid=(ll>0)&(ll<=oo)&(ll<=cc)&(hh>=oo)&(hh>=cc)&(v>0)&(obs==1)&(dv>=0)&(sp>0)
    tr=rr[rr.area=='TR']
    anchors=np.zeros(valid.shape,dtype=bool)
    anchors[days.get_indexer(tr.data),names.get_indexer(tr.codice)]=True
    assert (anchors&valid).sum()==xtra['nominal_with_later_anchor']
    dollar=np.nan_to_num(cc*v)
    def sums(x,k):
        v=np.vstack([np.zeros((1,x.shape[1])),x.cumsum(axis=0,dtype=float)])
        return v[k:]-v[:-k]
    liquid=(sums(dollar,21)>=C['adv_min']*21)&(sums(~valid,21)==0)
    touched=sums(anchors,21)>0
    rows=pd.read_csv(R/'01_TR_liquidita.csv')
    assert np.array_equal(rows.unrestricted[20:],liquid.sum(1))
    assert np.array_equal(rows.no_repairs[20:],(liquid&~touched).sum(1))
    # Exactly how often the last possible corroboration occurs after the decision.
    deadline=np.zeros_like(valid,dtype=int)-1
    deadline[days.get_indexer(tr.data),names.get_indexer(tr.codice)]=days.searchsorted(tr.dopo)
    not_known=pd.DataFrame(deadline).rolling(21).max().to_numpy()[20:]>np.arange(20,len(days))[:,None]
    affected=liquid&not_known
    verified.update(adv_not_yet_corroborated=int(affected.sum()),
                    adv_days_not_yet_corroborated=int(affected.any(1).sum()),
                    adv_ids_not_yet_corroborated=int(affected.any(0).sum()),
                    exposure_253_valid_adv=int(rows.susceptible.sum()),
                    year2026_adv_median=float(rows[rows.date>='2026'].unrestricted.median()),
                    year2026_without_repairs=float(rows[rows.date>='2026'].no_repairs.median()))
    assert affected.sum()<=xtra['adv_affected_cells']
    (R/'01_riscontro.json').write_text(json.dumps(verified,indent=2)+'\n')
    print(verified)
    overall=all(line['pass_gate'] for line in status)
    (R/'gate01.json').write_text(json.dumps(dict(gate='ALFY-01',pass_gate=overall,
                      source='inputs.sha256',markets=status),indent=2)+'\n')
    print('ALFY-01',overall)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    verify(Path(sys.argv[1]))
