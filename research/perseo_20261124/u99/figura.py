"""Generate the three paired comparisons from the archived origin scores."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def render(results, destination):
    data = pd.read_csv(results/"confronti.csv")
    cases = [
        ("errore_vol", "vol21", "persistenza21", "Volatilità futura", "Rapporto 21/63 rispetto a ripetere la volatilità recente"),
        ("errore", "vol21", "storico", "Percorso dei prezzi", "Rapporto 21/63 aggiunto alla stima U98"),
        ("errore", "prezzi_affini_fase", "prezzi_affini_cos", "Anticipo dei prezzi affini", "Sfasamento aggiunto al solo allineamento"),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(7.1, 7.6))
    for ax, (measure, model, ref, title, caption) in zip(axes, cases):
        table = data.query("misura == @measure and modello == @model and controllo == @ref").set_index("mercato")
        for y, market in enumerate(["TR", "USA", "EU"]):
            gain, lo, hi = 100*table.loc[market, ["riduzione", "inf95", "sup95"]].astype(float)
            ax.errorbar(gain, y, xerr=[[gain-lo], [hi-gain]], fmt="o", color="#006b64", capsize=3)
        ax.axvline(0, color="#637182", lw=.9, linestyle="--")
        ax.set_yticks([0, 1, 2], ["Trade Republic", "USA", "Europa"])
        ax.set_ylim(-.45, 2.45)
        ax.grid(axis="x", alpha=.2)
        ax.set_title(title+"\n"+caption, loc="left", fontsize=10)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="both", labelsize=9)
    fig.suptitle("Riduzione relativa dell’errore (%)", x=.19, ha="left", fontsize=16)
    fig.text(.19, .928, "Intervalli al 95% per blocchi di 13 settimane · scale orizzontali diverse", fontsize=9)
    fig.subplots_adjust(left=.19, right=.97, top=.84, bottom=.08, hspace=1.0)
    fig.savefig(destination, dpi=145, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    render(a.results, a.destination)
