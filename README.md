# AquaWise: Smart Irrigation Under Uncertainty

CS3081 Artificial Intelligence, Effat College of Engineering, Fall 2026
Instructor: Dr Naila Marir
Group: 3, Section: 2

## Links

- GitHub: https://github.com/FarisAiDev/AquaWise
- Video (4 minutes 55 seconds): https://drive.google.com/file/d/1Zb8XurIncbX9w3esQdS12gkX2W6xY3kS/view?usp=sharing

## About the project

Fixed irrigation schedules waste water, but smarter control is hard because soil sensors are noisy, rain forecasts are often wrong and some readings are missing. AquaWise decides how much to irrigate each day (0, 10, 20 or 30 mm) with a Bayesian network that infers the true soil moisture and the chance of rain, a Markov decision process (45 states) solved by value iteration, and a rule-based safety filter. Across 270 simulated 90-day wheat seasons per policy it uses 74.6 % less water than a fixed schedule, and its cost per season is 5.9 against 14.7 for a simple threshold-rule baseline.

## How to install

```bash
python -m pip install -r requirements.txt
```

## How to run the demo

```bash
python demo.py --scenario dry_hot --noise none --seed 3 --show 8
```

You should see: the first 8 days of one season (dry-hot weather, no sensor noise). Each row shows the noisy sensor reading, the rain forecast, the agent's belief (expected moisture and P(rain)), the water it chose, what a perfect-information oracle would choose, and the true moisture. At the end it compares water used, days in the optimal moisture band and oracle match for the fixed schedule, the rule baseline, AquaWise and the oracle.

Difficult case (20 % of soil readings missing, hot dry weather, high noise). Missing readings show as `--`:

```bash
python demo.py --scenario dry_hot --noise high --sensor-missing 0.2 --seed 10 --show 8
```

## Reproduce every number in the report

```bash
python test_simulator.py
python evaluate.py
python evaluate.py --sensor-missing 0.2 --out results_missing20
python plots.py
python tables.py
python evaluate.py --crop tomato --out results_tomato
python evaluate.py --crop tomato --sensor-missing 0.2 --out results_tomato_missing20
```

This runs 30 seeds x 3 weather scenarios x 3 noise levels for 5 policies (runtime depends on the computer) and writes `results/summary.csv`, `results/RESULTS.md`, `results/table_main.tex` and the figures in `results/figures/`.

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
| `AI_USE_LOG.md` | AI assistance and contribution record |

## Libraries

numpy, pandas, matplotlib, tabulate (all in `requirements.txt`). Python 3.9 or newer.

## Team

| Name | Student ID | What she or he did |
|---|---|---|
| Faris Almahdi | S24209780 | Project lead and primary contributor; overall coordination |
| Abdullah Alqurshi | S24209741 | Code follow-up and implementation review |
| Farah Shetaiwi | S23208830 | Project support and report preparation |

## Verified results

The standard wheat results (270 seasons per policy) were reproduced from the completed source: 152.48 mm of water compared with 600 mm for the fixed timer, 74.59% water savings, 76.01% days in the target band, 92.99% oracle match and a mean season cost of 5.90. At high noise with 20% missing soil readings, target-band compliance was 70.20%, below the 90% target. All eight supplied tests passed. Mean decision timing is machine-dependent.

The optional tomato validation uses the same commands with `--crop tomato` and a separate output directory, e.g. `python evaluate.py --crop tomato --out results_tomato`. Standard tomato results were 66.53% water savings, 82.49% target-band compliance and 90.12% oracle agreement.

## AI assistance

Group 3 developed and implemented the AquaWise source code, as confirmed by the team. Claude and Gemini were used for brainstorming only. ChatGPT assisted with code inspection, experimental verification (including supplementary tomato evaluation), results interpretation, drafting and formatting the report, presentation slides, poster and README, and preparing figures. Elicit and IEEE Xplore were used for literature discovery. Compliance with the course's 25% AI-generated-content limit per part has not been independently verified. See `AI_USE_LOG.md` for the contribution record.

ChatGPT also edited the team's recorded video.
