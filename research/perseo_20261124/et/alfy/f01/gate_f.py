"""Read-only release checks. No path from experimental flags to promotion."""
import argparse, csv, hashlib, json
from pathlib import Path

R = Path("results")
F = R / "gate01F.json"

def read(name):
    return json.loads((R / (name + ".json")).read_text())

def check(condition, msg):
    if not condition:
        raise ValueError(msg)

def digest(path):
    with open(path, "rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()

def validate():
    old, noise, panels = (read(s) for s in ("previous", "noise_gate", "panels"))
    keys = {"TR", "USA", "EU"}
    check(old["stage"] == "ALFY-01E" and old["adv_min"] == 1_000_000, "lineage")
    check(set(old["checks"]) == set(panels["panels"]) == keys, "universes")
    check(all(set(v)=={"cash","versions","exits","splits"} for v in old["checks"].values()), "controls")
    certified = sum(x=="PASS" for row in old["checks"].values() for x in row.values())
    strict = {k:v["strict"] for k,v in panels["panels"].items()}
    check(not old["allow_02"] and certified < 12 and not any(strict.values()), "changed eligibility")
    check(noise["pass"] and noise["tests"] == 28 and noise["replicas"] == 100 and noise["holm_min"] > .05, "noise")
    for path, h in noise["hashes"].items():
        check(digest(Path(path)) == h, path)
    for name,n in (("precheck",24), ("tests",23)):
        check(f"{n} passed" in (R / (name + ".txt")).read_text(), name)
    rows = list(csv.DictReader((R/"signal.csv").read_text().splitlines()))
    cfg = [a for a in rows if a["model"] != "mom63"]
    idx = {(a["market"], a["view"], a["H"], a["model"], a["target"]) for a in rows}
    check(len(idx)==len(rows)==84 and len(cfg)==72 and all(a["official"]=="False" for a in rows), "matrix")
    stats = read("summary")["comparison"]
    check(sum(a["nominal"]=="True" for a in cfg)==stats["nominal"], "signal")
    check(sum(a["robust"]=="True" for a in cfg)==stats["robust"]==0, "promotion")
    check(read("diagnostics")["split"]["automatic_promotions"]==0, "data")
    paths = [p for d in (Path("."),R) for p in d.iterdir() if p.is_file()
             and p!=F and p.name!="SHA256.txt" and p.suffix in {".md",".py",".csv",".txt",".json"}]
    return dict(stage="ALFY-01F", revision="F2", experiment="ALFY-02 EXPERIMENTAL",
                adv_min=old["adv_min"], currency=old["currency"], controls=old["checks"],
                explicit_PASS=certified, needed=12, strict_rows=strict, noise_family_pass=True,
                prechecks=24, delivery_checks=23, stats=stats, allow_02=False, allow_03=False,
                sha256={str(p):digest(p) for p in sorted(paths)})

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group(required=True)
    for key in ["verify","require-02"]:
        op.add_argument("--"+key,action="store_true")
    args=parser.parse_args()
    state = validate()
    check(state==read("gate01F"), "inconsistent release")
    print("ALFY-01F F2 verified. Official ALFY-02 STOP. ALFY-03 STOP.")
    if args.require_02:
        raise SystemExit(2)
