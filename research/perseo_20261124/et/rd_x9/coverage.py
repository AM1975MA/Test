from base import *
r=[]
for m in areas:
    s=pd.read_parquet(P/f's_{m}.parquet')
    assert not s.duplicated(['t','h','j']).any()
    for h in [5,21]:
        a=s[(s.h==h)&s.date.dt.year.between(2022,2024)]
        b=a[(a.src&1)>0]
        r.append(dict(area=m,H=h,proposte=len(a),date=a.t.nunique(),solo_X7=b.t.nunique(),nel_2024=a.loc[a.date.dt.year==2024,'t'].nunique(),totale=len(s[s.h==h])))
save(r,'copertura')
print(pd.DataFrame(r).to_string(index=False))
