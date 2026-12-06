"""Percorsi, dati del genitore e costanti della preregistrazione."""
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PARENT = Path(os.environ.get("PERSEO_PARENT", HERE.parent / "previsione_sfida")).resolve()
if "PERSEO_PROJECT" not in os.environ:
    root = HERE.parent
    os.environ["PERSEO_PROJECT"] = str(root / "code" if (root / "code/u109").exists() else root)
os.environ.setdefault("PERSEO_WORK", str(HERE.parent / "work"))
sys.path.insert(0, str(PARENT))
from dati import FEATURES, MARKETS, WORK, market, save
from episodi import state
PREV = PARENT / "risultati"
OUT = HERE / "risultati"
OUT.mkdir(exist_ok=True)
KEY = ["market", "date", "ticker"]
CUT = pd.Timestamp("2024-06-14")
VARS = ["kurt", "skew", "band_ret", "band_abs", "band_signed"]
VARIANTS = {"CALIBRATO": [], "CURTOSI": VARS[:1], "ASIMMETRIA": VARS[1:2],
            "SPETTRO": VARS[2:], "COMBINATO": VARS}
def load_csv(path):
    frame = pd.read_csv(path, float_precision="round_trip")
    for col in ("date","end","known"):
        if col in frame:
            frame[col] = pd.to_datetime(frame[col])
    return frame
