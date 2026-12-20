# AquaWise — AI Use and Contribution Record

**Course:** CS3081 – Artificial Intelligence  
**Semester:** Fall 2026  
**Group:** 3  
**Section:** 2  

## Source Code and AI Assistance

Group 3 developed and implemented the AquaWise source code, as confirmed by the team. Claude and Gemini were used for brainstorming only. ChatGPT assisted with code inspection, experimental verification (including supplementary tomato evaluation), results interpretation, drafting and formatting the report, presentation slides, poster and README, and preparing figures. Elicit and IEEE Xplore were used for literature discovery.

Compliance with the course's 25% AI-generated-content limit per part has not been independently verified.

## Source Code Contributions

| File | Author (Team-Confirmed) | Scope |
|---|---|---|
| `bayes_net.py` | Group 3 | Bayesian inference and belief estimation |
| `discretizer.py` | Group 3 | Mapping beliefs to MDP states |
| `mdp_policy.py` | Group 3 | Transition model and value iteration |
| `safety_filter.py` | Group 3 | Irrigation safety rules |
| `agent.py`, `config.py`, `simulator.py` | Group 3 | Agent integration, configuration and simulator |
| `policies.py`, `evaluate.py`, `demo.py`, `plots.py`, `tables.py`, `test_simulator.py` | Group 3 | Baselines, experiments, demonstration, visualization, tables and tests |

## Team Contributions

| Member | Contribution |
|---|---|
| Faris Almahdi | Project lead and primary contributor; overall coordination |
| Abdullah Alqurshi | Code follow-up and implementation review |
| Farah Shetaiwi | Project support and report preparation |

## Evaluation Note

The recorded tuning procedure uses seeds 100–119 for selecting the bin margin and process-noise setting, and seeds 0–29 for reported evaluation. The tuning history was not independently reproduced. The supplied results and eight tests were checked for reproducibility; execution timing varies by machine.
