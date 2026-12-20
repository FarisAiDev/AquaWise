# AquaWise: Smart Irrigation Under Uncertainty

CS3081 Artificial Intelligence, Effat College of Engineering, Fall 2026
Instructor: Dr Naila Marir
Group: [X], Section: [1 / 2]

## Links

- GitHub: [paste link]
- Video (5 minutes maximum): [paste link]

## About the project

Fixed irrigation schedules waste water, but smarter control is hard because soil sensors are noisy, rain forecasts are often wrong and some readings are missing. AquaWise decides how much to irrigate each day (0, 10, 20 or 30 mm) with a Bayesian network that infers the true soil moisture and the chance of rain, a Markov decision process (45 states) solved by value iteration, and a rule-based safety filter. Over 270 simulated 90-day wheat seasons it uses 74.6 % less water than a fixed schedule, and its cost per season is 5.9 against 14.7 for a simple threshold-rule baseline.

## How to install

```bash
python -m pip install -r requirements.txt
```

## How to run the demo

```bash
python demo.py
```

You should see: the first 10 days of one season (mixed weather, high sensor noise). Each row shows the noisy sensor reading, the rain forecast, the agent's belief (expected moisture and P(rain)), the water it chose, what a perfect-information oracle would choose, and the true moisture. At the end it compares water used, days in the optimal moisture band and oracle match for the fixed schedule, the rule baseline, AquaWise and the oracle.

Difficult case (20 % of soil readings missing, hot dry weather, high noise). Missing readings show as `--`:

```bash
python demo.py --scenario dry_hot --noise high --sensor-missing 0.2 --seed 10
```

## Reproduce every number in the report

```bash
python test_simulator.py
python evaluate.py
python evaluate.py --sensor-missing 0.2 --out results_missing20
python plots.py
python tables.py
```

This runs 30 seeds x 3 weather scenarios x 3 noise levels for 5 policies (under 30 seconds) and writes `results/summary.csv`, `results/RESULTS.md`, `results/table_main.tex` and the figures in `results/figures/`.

## Project files

| File | What it does |
|---|---|
| `bayes_net.py` | Dynamic Bayesian network, exact inference over true moisture, rain and weather regime |
| `discretizer.py` | Belief to one of 45 MDP states (5 moisture x 3 rain x 3 growth stages) |
| `mdp_policy.py` | Monte-Carlo transition model, value iteration (gamma 0.95) |
| `safety_filter.py` | Three rules: drought guard, rain skip, overflow cap |
| `agent.py` | Connects the four modules: evidence, belief, state, action, safety check |
| `simulator.py`, `config.py` | Farm simulator (daily soil water balance) and all constants |
| `policies.py` | Baselines: B1 fixed schedule, B2 threshold rule, B3 MDP without the Bayesian network, and the oracle |
| `evaluate.py`, `plots.py`, `tables.py`, `demo.py` | Experiments, figures, tables, demo |
| `AI_USE_LOG.md` | Which files were written with AI |

## Libraries

numpy, pandas, matplotlib, tabulate (all in `requirements.txt`). Python 3.9 or newer.

## Team

| Name | Student ID | What she or he did |
|---|---|---|
| [Student 1] | [ID] | [work] |
| [Student 2] | [ID] | [work] |
| [Student 3] | [ID] | [work] |
| [Student 4] | [ID] | [work] |
