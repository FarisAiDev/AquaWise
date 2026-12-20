# AquaWise: Smart Irrigation Under Uncertainty

**Course:** CS3081 – Artificial Intelligence  
**University:** Effat University – College of Engineering  
**Semester:** Fall 2026  
**Instructor:** Dr. Naila Marir  
**Group:** 3  
**Section:** 2  

## Project Links

- GitHub: https://github.com/FarisAiDev/AquaWise
- Video Presentation: Pending

## About the Project

AquaWise is an intelligent irrigation decision-support system designed to reduce unnecessary water consumption while maintaining suitable soil moisture levels under uncertain environmental conditions.

The system combines three classical artificial intelligence techniques:

- Bayesian Networks for reasoning under uncertainty.
- Markov Decision Processes (MDPs) for irrigation decision-making.
- Rule-based reasoning for irrigation safety checks.

AquaWise selects daily irrigation actions of 0, 10, 20, or 30 mm based on estimated soil moisture, rainfall probability, and crop growth stage.

## Installation

Install the required Python libraries:

```bash
python -m pip install -r requirements.txt
```

## Running the Project

Run the standard demonstration:

```bash
python demo.py
```

Run a difficult scenario with high sensor noise and 20% missing soil sensor readings:

```bash
python demo.py --scenario dry_hot --noise high --sensor-missing 0.2 --seed 10
```

The demonstration displays sensor readings, rainfall forecasts, estimated soil conditions, irrigation decisions, and performance comparisons.

## Reproducing the Experimental Results

```bash
python test_simulator.py
python evaluate.py
python evaluate.py --sensor-missing 0.2 --out results_missing20
python plots.py
python tables.py
```

Supplementary tomato crop evaluations:

```bash
python evaluate.py --crop tomato --out results_tomato
python evaluate.py --crop tomato --sensor-missing 0.2 --out results_tomato_missing20
```

The standard evaluation uses 30 random seeds, three weather scenarios, three sensor noise levels, and five irrigation policies.

## Experimental Results

The following results were verified across 270 simulated wheat seasons per policy.

| Performance Metric | AquaWise |
|---|---:|
| Average irrigation water | 152.48 mm |
| Fixed-schedule irrigation | 600 mm |
| Water savings | 74.59% |
| Days within optimal moisture range | 76.01% |
| Oracle agreement | 92.99% |
| Average seasonal cost | 5.90 |

AquaWise substantially reduced irrigation water consumption compared with the fixed-schedule baseline.

Under the difficult scenario involving high sensor noise and 20% missing readings, AquaWise achieved 70.20% target-band compliance and 91.80% oracle agreement. The 90% moisture compliance target was not achieved, identifying an opportunity for future improvement.

All eight supplied tests passed during verification.

## Repository Structure

| File or Folder | Purpose |
|---|---|
| `agent.py` | Integrates the AI decision-making components |
| `bayes_net.py` | Bayesian inference under uncertainty |
| `config.py` | System settings and configuration |
| `demo.py` | Project demonstration |
| `discretizer.py` | Converts beliefs into discrete MDP states |
| `evaluate.py` | Experimental evaluation |
| `mdp_policy.py` | MDP model and value iteration |
| `plots.py` | Generates experimental graphs |
| `policies.py` | Baseline irrigation policies |
| `safety_filter.py` | Rule-based irrigation safety checks |
| `simulator.py` | Simulates soil moisture and environmental conditions |
| `tables.py` | Generates results tables |
| `test_simulator.py` | System testing |
| `requirements.txt` | Required Python libraries |
| `results/` | Standard experimental results and figures |
| `results_missing20/` | Missing-sensor experimental results |
| `AI_USE_LOG.md` | AI assistance and contribution record |

## Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib
- Tabulate
- Bayesian Networks
- Markov Decision Processes
- Value Iteration
- Rule-Based Reasoning

## Team Members

| Team Member | Contribution |
|---|---|
| Faris Almahdi | Project lead and primary contributor; overall coordination |
| Abdullah Alqurshi | Code follow-up and implementation review |
| Farah Shetaiwi | Project support and report preparation |

## AI Assistance

Group 3 developed and implemented the AquaWise source code, as confirmed by the team. Claude and Gemini were used for brainstorming only. ChatGPT assisted with code inspection, experimental verification (including supplementary tomato evaluation), results interpretation, drafting and formatting the report, presentation slides, poster and README, and preparing figures. Elicit and IEEE Xplore were used for literature discovery.

Compliance with the course's 25% AI-generated-content limit per part has not been independently verified.

## Conclusion

AquaWise demonstrates how classical artificial intelligence techniques can support intelligent irrigation decisions under uncertainty. The experimental results show substantial water savings and strong decision agreement with the oracle, while highlighting opportunities to improve moisture compliance under challenging environmental conditions.

---

CS3081 Artificial Intelligence – Final Project  
Effat University | Group 3 | Section 2 | Fall 2026
