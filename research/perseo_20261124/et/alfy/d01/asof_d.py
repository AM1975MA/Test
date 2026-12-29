"""Point-in-time consumer. Wall times must be explicit, unversioned snapshots are not usable."""
import pandas as pd
def version_at(frame,decision,keys):
    required=set(keys)|{'date','revision_id','known_at'}
    if not required<=set(frame.columns):raise ValueError('missing version metadata')
    if not keys or frame[list(keys)+['date']].isna().any().any():raise ValueError('missing key')
    t=pd.Timestamp(decision)
    if t.tz is None or not isinstance(frame.known_at.dtype,pd.DatetimeTZDtype):raise ValueError('timezone')
    # A revision not yet available must never suppress an older usable one.
    ok=frame.known_at.le(t)&frame.revision_id.notna()&frame.revision_id.astype(str).str.strip().ne('')
    ok&=frame.date.lt(t.tz_localize(None).normalize()+pd.Timedelta(days=1))
    v=frame.loc[ok].sort_values('known_at')
    if v.duplicated([*keys,'date','known_at']).any():raise ValueError('conflicting simultaneous versions')
    return v.drop_duplicates([*keys,'date'],keep='last').reset_index(drop=True)
