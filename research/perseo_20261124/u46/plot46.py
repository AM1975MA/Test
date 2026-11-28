"""Create the opening-equity and drawdown chart from the saved accounts."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
raw = pd.read_csv(ROOT/"results"/"NAV.csv",parse_dates=["date"])
source = raw.query('bps==15 and lag==0')
markets = {"USA":"USA","EU":"Europa","TR":"Trade Republic"}
rules = {"U38":("U38","#243c5a"),"U44_LOCALE":("U44 locale","#2a867a"),
          "PRED_2":("U46, due ETF","#d18b4d"),"PRED_4":("U46, quattro ETF","#a84333")}

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.titleweight":"bold"})
fig,axes = plt.subplots(3,2,figsize=(11.5,8),layout="constrained",sharex=True)
for row,(market,label) in enumerate(markets.items()):
    cap,risk = axes[row]
    for rule,(name,color) in rules.items():
        data = source.query('market==@market and rule==@rule')
        cap.plot(data.date,data.nav,lw=1.5,label=name,color=color)
        dd = 100*(data.nav/data.nav.cummax()-1.)
        risk.plot(data.date,dd,lw=1.3,color=color)
    cap.set_yscale("log")
    cap.set_ylim(bottom=.47)
    risk.set_ylim(-61,2)
    cap.set_ylabel(label+"\ncapitale × iniziale")
    risk.set_ylabel("Drawdown (%)")
    for ax in (cap,risk):
        ax.grid(axis="y",color="#d9dfe5",alpha=.75)
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
axes[0,0].set_title("Valore del conto, scala logaritmica",loc="left")
axes[0,1].set_title("Perdita dal massimo precedente",loc="left")
axes[0,0].legend(loc="upper left",frameon=False,ncols=2,fontsize=8)
fig.suptitle("Perseo · Confronto integrale da gennaio 2020 a luglio 2026",ha="left",x=.015,fontweight="bold")
fig.savefig(ROOT/"PERSEO_U46_CONFRONTO.png",dpi=160)
