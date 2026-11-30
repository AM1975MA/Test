"""Conferme estere per famiglie economiche riscontrate negli archivi congelati."""
from functools import lru_cache
from zipfile import ZipFile
import numpy as np
import pandas as pd
from panieri import snapshot


class Conferme:
    def __init__(self,markets,inputs,project):
        self.markets=markets
        local=pd.read_csv(project/'u69/FAMIGLIE.csv')
        tr=pd.read_csv(project/'u64/results/CATALOGO_TR.csv')
        eu=local[local.market=='EU']
        by_isin=tr.dropna(subset=['family']).set_index('isin').family.to_dict()
        iso_eu=eu.set_index('ticker')['isin'].to_dict()
        # Prefer an exact ISIN link, otherwise retain the identical index/hedge label.
        self.keys={};self.security={};self.mapping=[]
        with ZipFile(inputs/'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as archive:
            links=pd.read_csv(archive.open('OLC108/mapping/USA149_EUR_CROSSWALK.csv'))
        self.us_isin=dict(links[links.equivalence_type=='same_isin_eur_listing'][['us_ticker','isin']].values)
        eu_fallback=dict(zip(eu['isin'],eu.family,strict=True))
        good=links[links.equivalence_type.isin(['ucits_same_index','different_ucits_same_index','same_index_ucits','same_isin_eur_listing']) &
                   links.hedged.astype(str).str.lower().eq('false')]
        us_keys={}
        for row in good.itertuples():
            key=by_isin.get(row.isin,eu_fallback.get(row.isin))
            if key is not None and (' | ' not in key or key.endswith(' | APERTO')):
                us_keys.setdefault(row.us_ticker,set()).add(key)
        for label,m in markets.items():
            aliases={}
            for f in m.families:
                if label=='TR':
                    opts={f}
                elif label=='EU':
                    isins=eu.loc[eu.family==f,'isin']
                    opts={by_isin[i] for i in isins if i in by_isin}
                    if not opts:
                        opts={f}
                else:
                    opts=set()
                    for ticker in local.loc[(local.market=='USA')&(local.family==f),'ticker']:
                        opts.update(us_keys.get(ticker,set()))
                if len(opts)==1:
                    aliases[f]=next(iter(opts))
            counts=pd.Series(list(aliases.values())).value_counts()
            self.keys[label]=[aliases.get(f) if counts.get(aliases.get(f),0)==1 else None for f in m.families]
            self.security[label]=[str(n) if label=='TR' else iso_eu[n] if label=='EU' else self.us_isin.get(n,'USA:'+str(n)) for n in m.names]
            self.mapping.extend(dict(market=label,family=f,exposure=key) for f,key in zip(m.families,self.keys[label],strict=True) if key is not None)

    @lru_cache(maxsize=384)
    def source(self,label,signal):
        m=self.markets[label]
        j=m.dates.searchsorted(signal)-1
        starts=np.array([v.entry for v in m.months])
        t=starts.searchsorted(j,side='right')-1
        if t<0 or j<128 or (signal-m.dates[j]).days>7:
            return {},None
        month=m.months[t]
        ids,state,x=snapshot(m,month,j)
        if x is None:
            return {},None
        out={}
        for loc,f in enumerate(ids):
            key=self.keys[label][f]
            if key is None:
                continue
            rep=month.reps[f]
            recent=np.flatnonzero(np.isfinite(m.close[j-2:j+1,rep]))
            if not len(recent):
                continue
            quoted=m.dates[j-2+recent[-1]]
            assert quoted<=m.dates[j]<signal and m.dates[month.entry]<=m.dates[j]
            out[key]=(x[loc,:2].copy(),self.security[label][rep],str(m.names[rep]),quoted,m.dates[j])
        return out,state

    def resolve(self,m,month,pool,signal,stamp):
        foreign=[(key,self.source(key,signal)[0]) for key in ('USA','EU','TR') if key!=m.label]
        matrix=np.zeros((len(m.families),3));votes=[]
        for f in pool:
            key=self.keys[m.label][f];rep=month.reps[f];ident=self.security[m.label][rep]
            if key is None:
                continue
            for source,book in foreign:
                if key not in book:
                    continue
                features,security,listing,quote,asof=book[key]
                if security==ident or listing==str(m.names[rep]):
                    continue
                matrix[f]=[*features,1.]
                votes.append(dict(target=m.label,date=stamp,signal=str(signal.date()),family=m.families[f],
                    exposure=key,security=ident,source=source,source_security=security,source_listing=listing,
                    asof=str(asof.date()),last_quote=str(quote.date()),rs21=features[0],rs63=features[1]))
                break
        assert len({v['exposure'] for v in votes})==len(votes)
        return matrix,votes
