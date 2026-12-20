# AI use log (keep this honest - it feeds the AI-Use Statement in the report)

The course allows 25 % AI-generated content per part. Track it here as you go.

| File | Written by | Notes |
|---|---|---|
| config.py, simulator.py, policies.py, agent.py | Claude (AI) | support code; all constants are assumptions |
| evaluate.py, demo.py, plots.py, test_simulator.py | Claude (AI) | harness, demo, figures, tests; extended on 19 Dec (season cost metric, --sensor-missing in demo, figure 3, module tests) |
| tables.py | Claude (AI) | added 19 Dec; builds the report tables from the result CSVs |
| bayes_net.py | Claude (AI) | team skeleton; inference logic written by Claude on 19 Dec |
| discretizer.py | Claude (AI) | team skeleton; binning logic written by Claude on 19 Dec |
| mdp_policy.py | Claude (AI) | team skeleton; MDP model and value iteration written by Claude on 19 Dec |
| safety_filter.py | Claude (AI) | team skeleton; rules written by Claude on 19 Dec |
| README.md | Claude (AI) | filled in from the course template |

Tuning note: the bin margin (LOW_MARGIN) and process noise were chosen on seeds
100-119 only. All reported results use seeds 0-29.

Update the "Written by" column if that changes (e.g. if a team member rewrites
part of a file). Describe that in the report too.
