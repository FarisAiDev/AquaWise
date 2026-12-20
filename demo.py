"""
demo.py - Demonstrates AquaWise operating across a simulated irrigation season.

    python demo.py
    python demo.py --scenario dry_hot --noise high --seed 3 --show 15
"""
import argparse
from config import SEASON_DAYS
from simulator import FarmSimulator
from policies import make_policy
from evaluate import run_season


def fmt(x, nd=1):
    return "  -- " if x is None else f"{x:5.{nd}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crop", default="wheat")
    ap.add_argument("--scenario", default="mixed", choices=["dry_hot", "rainy", "mixed"])
    ap.add_argument("--noise", default="high", choices=["none", "low", "high"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--show", type=int, default=10, help="how many days to print")
    ap.add_argument("--sensor-missing", type=float, default=0.0,
                    help="difficult case: share of days with no soil reading, e.g. 0.2")
    args = ap.parse_args()

    def season(name):
        sim = FarmSimulator(args.crop, args.scenario, args.noise, args.seed,
                            sensor_missing=args.sensor_missing)
        return run_season(make_policy(name, args.crop, args.noise), sim, trace=True)

    print(f"AquaWise demo | crop={args.crop} scenario={args.scenario} "
          f"noise={args.noise} seed={args.seed} sensor-missing={args.sensor_missing}\n")
    res, trace = season("AquaWise")
    print("day | sensor | forecast | belief: moisture, P(rain) | irrigate | oracle | true moisture")
    for r in trace[:args.show]:
        b = r["belief"] or {}
        fc = {None: "missing", 0: "no rain", 1: "rain"}[r["forecast"]]
        print(f"{r['day']:3d} | {fmt(r['reading'])}  | {fc:8s} | "
              f"{fmt(b.get('moisture_mean'))}, {fmt(b.get('p_rain'), 2)}      | "
              f"{r['action']:4d} mm  | {r['oracle']:3d} mm | {r['true_after']:5.1f}")
    print(f"\nSeason of {SEASON_DAYS} days:        water   in-band   oracle-match")
    for name in ["B1_fixed", "B2_rules", "AquaWise", "Oracle"]:
        m = res if name == "AquaWise" else season(name)[0]
        print(f"  {name:12s}  {m['water_mm']:6.0f} mm   {m['days_in_band_pct']:5.1f} %    "
              f"{m['oracle_match_pct']:5.1f} %")


if __name__ == "__main__":
    main()
