"""
evaluate.py - Runs experimental evaluations and compares irrigation policies.

    python evaluate.py              # 30 seeds x 3 scenarios x 3 noise levels
    python evaluate.py --quick      # 5 seeds, for testing
    python evaluate.py --sensor-missing 0.2   # difficult case: 20 % missing sensor data

Writes results/raw_results.csv (one row per season) and results/summary.csv.
Every number in the report/poster/slides should come from these files.
"""
import argparse
import os
import time
import pandas as pd

from config import ACTIONS_MM, NOISE_LEVELS, SCENARIOS, SEASON_DAYS
from simulator import FarmSimulator
from policies import make_policy, POLICY_NAMES


def run_season(policy, sim, trace=False):
    """Run one season. Returns a dict of metrics (and a day-by-day trace if asked)."""
    policy.reset(sim)
    water = drain = cost = 0.0
    in_band = match = stress_days = 0
    times, rows = [], []
    while not sim.done:
        obs = sim.observe()
        best = sim.oracle_action()             # what a perfect-information agent would do
        t0 = time.perf_counter()
        action = int(policy.act(obs))
        times.append(time.perf_counter() - t0)
        if action not in ACTIONS_MM:
            raise ValueError(f"{policy.name} returned {action}; must be one of {ACTIONS_MM}")
        before = sim.moisture
        info = sim.step(action)
        water += action
        drain += info["drainage_mm"]
        cost += info["cost"]
        in_band += info["in_band"]
        stress_days += info["stress"] > 0
        match += action == best
        if trace:
            rows.append(dict(day=obs["day"], reading=obs["sensor_moisture"],
                             forecast=obs["rain_forecast"], true_before=before,
                             true_after=info["new_moisture"], rain_mm=info["rain_mm"],
                             action=action, oracle=best,
                             belief=getattr(policy, "last_belief", None)))
    n = sim.days
    out = dict(water_mm=water, drainage_mm=drain, days_in_band_pct=100 * in_band / n,
               stress_days=stress_days, oracle_match_pct=100 * match / n,
               season_cost=cost,
               ms_per_decision=1000 * sum(times) / n)
    return (out, rows) if trace else out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crop", default="wheat")
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--days", type=int, default=SEASON_DAYS)
    ap.add_argument("--sensor-missing", type=float, default=0.0)
    ap.add_argument("--out", default="results")
    ap.add_argument("--quick", action="store_true", help="only 5 seeds")
    args = ap.parse_args()
    n_seeds = 5 if args.quick else args.seeds
    os.makedirs(args.out, exist_ok=True)

    rows = []
    for noise in NOISE_LEVELS:
        policies, setup = {}, {}
        for name in POLICY_NAMES:
            t0 = time.perf_counter()
            policies[name] = make_policy(name, args.crop, noise)   # value iteration happens here
            setup[name] = time.perf_counter() - t0
        for scenario in SCENARIOS:
            for seed in range(n_seeds):
                for name, pol in policies.items():
                    sim = FarmSimulator(args.crop, scenario, noise, seed,
                                        days=args.days, sensor_missing=args.sensor_missing)
                    m = run_season(pol, sim)
                    rows.append(dict(policy=name, scenario=scenario, noise=noise, seed=seed,
                                     setup_runtime_s=setup[name], **m))
        print(f"finished noise level: {noise}")

    df = pd.DataFrame(rows)
    key = ["scenario", "noise", "seed"]
    b1 = df[df.policy == "B1_fixed"][key + ["water_mm"]].rename(columns={"water_mm": "b1_water"})
    df = df.merge(b1, on=key)
    df["water_saving_pct"] = 100 * (1 - df.water_mm / df.b1_water)
    df["policy"] = pd.Categorical(df.policy, POLICY_NAMES, ordered=True)
    df.to_csv(os.path.join(args.out, "raw_results.csv"), index=False)

    cols = dict(water_mm=("water_mm", "mean"), water_sd=("water_mm", "std"),
                saving_pct=("water_saving_pct", "mean"),
                in_band_pct=("days_in_band_pct", "mean"),
                drainage_mm=("drainage_mm", "mean"),
                stress_days=("stress_days", "mean"),
                season_cost=("season_cost", "mean"),
                oracle_match_pct=("oracle_match_pct", "mean"),
                ms_per_decision=("ms_per_decision", "mean"),
                setup_s=("setup_runtime_s", "mean"))
    summary = df.groupby(["policy", "scenario", "noise"], observed=True).agg(**cols).reset_index()
    summary.to_csv(os.path.join(args.out, "summary.csv"), index=False)
    overall = df.groupby("policy", observed=True).agg(**cols).drop(columns="water_sd")

    pd.set_option("display.width", 200)
    print(f"\nOVERALL (crop={args.crop}, {n_seeds} seeds, {args.days} days, "
          f"sensor-missing={args.sensor_missing})")
    print(overall.round(2).to_string())

    a = overall.loc["AquaWise"]
    print("\nCHECK AGAINST YOUR POSTER TARGETS (AquaWise, averaged over everything):")
    for label, ok, val in [
        ("water saving >= 15 %", a.saving_pct >= 15, f"{a.saving_pct:.1f} %"),
        ("matches oracle >= 90 % of days", a.oracle_match_pct >= 90, f"{a.oracle_match_pct:.1f} %"),
        ("in optimal band >= 90 % of days", a.in_band_pct >= 90, f"{a.in_band_pct:.1f} %"),
        ("decision time < 2 s", a.ms_per_decision < 2000, f"{a.ms_per_decision:.3f} ms")]:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: {val}")
    print(f"\nSaved {args.out}/raw_results.csv and {args.out}/summary.csv")


if __name__ == "__main__":
    main()
