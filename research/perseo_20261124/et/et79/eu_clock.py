"""Use archived monthly EXSA.DE trend and Xetra sessions without a live exchange calendar."""
from core79 import *
def install():
    from types import ModuleType
    directory=Q/'inputs/Perseo_F29'
    previous=source('inputs/Perseo_F29/results/calendar_eu.csv.gz').query('ticker=="EXSA.DE"')
    previous.index=pd.to_datetime(previous.date).dt.to_period('M')
    schedule=source('studio/risultati/p01_sedute.csv').query('market=="EU" and venue_proxy=="XETR" and session')
    days=pd.DatetimeIndex(schedule.date)
    def trend(history,day):
        assert list(history.columns)==['EXSA.DE'] and (history.index<day).all()
        mo=day.to_period('M')
        if mo in previous.index:
            r=previous.loc[mo]
            assert pd.Timestamp(r.date)<=day and pd.Timestamp(r.last_local_session)<day
            value=r.trend
        else:
            last=days[days<mo.start_time];last=last[~last.to_period('M').duplicated(keep='last')][-10:]
            assert len(last)==10
            px=history.reindex(last)['EXSA.DE']
            value=px.iloc[-1]/px.mean()-1 if px.notna().all() and (px>0).all() else np.nan
        return pd.Series({'EXSA.DE':value})
    v=ModuleType('venues');v.trend=trend;sys.modules['venues']=v
