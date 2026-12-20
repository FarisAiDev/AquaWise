"""
tables.py - turns the result CSVs into the tables used in the report, slides
and poster.   [AI-written support code]
Run evaluate.py (normal + --sensor-missing 0.2 --out results_missing20) first.
    python tables.py
Writes results/RESULTS.md (readable) and results/table_main.tex (for Overleaf).
"""
import pandas as pd
import mdp_policy

ORDER = ["B1_fixed", "B2_rules", "B3_mdp_no_bn", "AquaWise", "Oracle"]
COLS = {"season_cost": "Cost/season", "water_mm": "Water (mm)",
        "days_in_band_pct": "In band (%)", "stress_days": "Stress days",
        "drainage_mm": "Drainage (mm)", "oracle_match_pct": "Oracle match (%)"}


def table(df, by):
    t = df.groupby(by, observed=True)[list(COLS)].mean().round(1).rename(columns=COLS)
    return t.reindex(ORDER, level=0) if isinstance(t.index, pd.MultiIndex) else t.reindex(ORDER)


def main():
    raw = pd.read_csv("results/raw_results.csv")
    miss = pd.read_csv("results_missing20/raw_results.csv")
    n = raw.seed.nunique()
    overall = table(raw, "policy")
    overall["Water saving vs B1 (%)"] = raw.groupby("policy").water_saving_pct.mean().round(1)

    def hi(d):
        return d[d.noise == "high"]

    hard = pd.DataFrame({"high noise": table(hi(raw), "policy")["Cost/season"],
                         "high noise + 20 % missing": table(hi(miss), "policy")["Cost/season"]})
    ms = raw[raw.policy == "AquaWise"].ms_per_decision.mean()

    lines = [f"# AquaWise results (wheat, {n} seeds x 3 scenarios x 3 noise levels, 90-day seasons)",
             "", "## Table 1: all policies, averaged over every scenario and noise level", "",
             overall.to_markdown(), "",
             "## Table 2: by noise level", "", table(raw, ["policy", "noise"]).reset_index().to_markdown(index=False), "",
             "## Table 3: difficult case, cost per season at high noise", "", hard.to_markdown(), "",
             f"AquaWise decision time: {ms:.2f} ms per day.", "",
             "## MDP policy from value iteration (high noise level, mm of water per state)", "", "```",
             mdp_policy.describe(mdp_policy.solve("wheat", "high")), "```", ""]
    open("results/RESULTS.md", "w").write("\n".join(lines))

    # LaTeX table for the report (booktabs style, fits one ACL column width with \small)
    keep = ["Cost/season", "Water (mm)", "In band (%)", "Stress days", "Oracle match (%)"]
    body = "\n".join(f"{p.replace('_', chr(92) + '_')} & " + " & ".join(f"{v:.1f}" for v in overall.loc[p, keep]) + r" \\"
                     for p in ORDER)
    tex = (r"\begin{table}[t]" "\n" r"\centering\small" "\n" r"\setlength{\tabcolsep}{3pt}" "\n"
           r"\begin{tabular}{lrrrrr}" "\n" r"\hline" "\n"
           r"Policy & Cost & Water & In band & Stress & Oracle \\" "\n"
           r" & /season & (mm) & (\%) & days & match (\%) \\" "\n" r"\hline" "\n"
           + body + "\n" r"\hline" "\n" r"\end{tabular}" "\n"
           rf"\caption{{Mean results over {n} seeds, 3 weather scenarios and 3 noise levels "
           r"(270 seasons of 90 days per policy, wheat). Lower cost is better.}" "\n"
           r"\label{tab:main}" "\n" r"\end{table}" "\n")
    open("results/table_main.tex", "w").write(tex)
    print("Saved results/RESULTS.md and results/table_main.tex")


if __name__ == "__main__":
    main()
