"""Convenzioni condivise tra generazione, stima e verifica di ET22."""
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path("risultati")
DATA = Path("dati")
H = ("M", "21")
M = ("USA", "EU", "TR")
KEY = ["market", "date", "ticker"]
PLAN = KEY[:2]
SEED = 20261213
START = "2023-04-01"
B = ["prob", "distanza", "su", "stima", "mod_stima", "position",
     "titolare", "quota_su", "EU", "TR"]
R = ["abs_r1", "abs_r3", "renergia"]
P = R + ["stability", "persistence", "quality", "accordo"]
C = ["vel_media", "vel_ultima", "accelerazione", "dispersione", "energia",
     "vel_regolare", "scarto"]
BLOCKS = {"B": B, "R": B+R+["gapR"], "P": B+P+["gapP"],
          "C": B+P+["gapP"]+C+["gapC"]}
BLOCKS["Placebo"] = B+["mix_"+c for c in BLOCKS["C"][len(B):]]
MODELS = list(BLOCKS)
ALL = ["Grezzo", "Storico"] + MODELS

def save(df, file):
    gz = str(file).endswith(".gz")
    df.to_csv(file, index=False, compression={"method":"gzip","mtime":0} if gz else None)

def read(file):
    return pd.read_csv(file, float_precision="round_trip", dtype={"h":str, "ticker":str})

def wrap(rad):
    return np.angle(np.exp(1j*rad))

def motion(u, stability):
    """I sette passi separano velocità costante e fase quasi ferma."""
    step = np.angle(u[:,1:]*np.conj(u[:,:-1]))
    assert step.shape[1]==7
    speed = step/3
    avg = np.abs(speed.mean(1))
    value = np.column_stack([avg, abs(speed[:,-1]),
        abs(wrap(step[:,-1]-step[:,-2]))/9, speed.std(1),
        (speed**2).mean(1), avg*np.asarray(stability),
        abs(wrap(step[:,-1]-step[:,:-1].mean(1)))])
    value[~np.isfinite(step).all(1)] = np.nan
    return pd.DataFrame(value, columns=C)
