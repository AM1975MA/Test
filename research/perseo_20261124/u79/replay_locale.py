"""Replay a local-score-only mandate with the U76 account and unchanged protections."""
import argparse
from pathlib import Path
import sys

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'u76'))
import engine
import run76
import selection
from verify76 import load_candidates, rebuild_account, verify_buys


def local_decision(*args, **kwargs):
    plan = selection.decide(*args, **kwargs)
    # Both slots were deliberately assigned a local mandate.
    plan['both_failed'] = False
    return plan


def disable_transfer(close, us_close, market, day, source_pair, permitted):
    return [None, None], pd.DataFrame(index=close.columns)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('market', choices=['EU', 'TR'])
    parser.add_argument('--out', type=Path, default=Path('work79/local'))
    parser.add_argument('--cache', type=Path, default=Path('work76'))
    args = parser.parse_args()
    selection.tracking = disable_transfer
    engine.decide = local_decision
    run76.main(args.market, args.cache, args.out)
    directory = args.out / args.market
    candidates = load_candidates(directory)
    checks = []
    for fee in (15, 30):
        orders = verify_buys(directory, fee, candidates)
        checks.append(dict(market=args.market, bps=fee, purchases=len(orders),
                           max_nav_error=rebuild_account(directory, args.market, fee, args.cache)))
    pd.DataFrame(checks).to_csv(directory / 'VERIFICA.csv', index=False)


if __name__ == '__main__':
    main()
