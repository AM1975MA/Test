from pathlib import Path
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def render(root):
    fig,axes=plt.subplots(1,3,figsize=(11,3.8),sharey=True)
    colors={"neutra":"#263947","interno":"#00766d","specifico":"#b45d27"}
    labels={"neutra":"Solo ticker","interno":"Ticker e cluster","specifico":"Storia specifica del cluster"}
    for m,ax,title in zip(["EU","USA","TR"],axes,["Europa","USA","Trade Republic"]):
        d=pd.read_csv(root/f"{m}_nav.csv.gz",parse_dates=["data"])
        d=d[(d.scelta=="libera")&(d.data>="2024-01-01")]
        for key in colors:
            g=d[d.modello==key]
            ax.plot(g.data,100*g.nav/g.apertura.iloc[0],label=labels[key],color=colors[key],
                    lw=1.6 if key!="specifico" else 1.1,linestyle="--" if key=="specifico" else "-")
        ax.axhline(100,lw=.6,color="#77838a")
        ax.grid(axis="y",alpha=.22)
        ax.spines[["top","right"]].set_visible(False)
        ax.set_title(title,loc="left",fontweight="bold")
        ax.set_xticks(pd.to_datetime(["2024-01-02","2025-01-02","2026-01-02"]),["2024","2025","2026"])
    axes[0].set_ylabel("Capitale netto, base 100")
    fig.suptitle("Allocazione mensile con scelta libera dei cluster",x=.08,ha="left",fontsize=15)
    handles,leg=axes[0].get_legend_handles_labels()
    fig.legend(handles,leg,loc="lower center",ncol=3,frameon=False)
    fig.subplots_adjust(left=.08,right=.99,top=.79,bottom=.22,wspace=.14)
    fig.savefig(root/"allocazione_cluster.png",dpi=140,bbox_inches="tight")
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    render(p.parse_args().out)
