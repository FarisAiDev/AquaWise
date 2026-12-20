# AquaWise results (wheat, 30 seeds x 3 scenarios x 3 noise levels, 90-day seasons)

## Table 1: all policies, averaged over every scenario and noise level

| policy       |   Cost/season |   Water (mm) |   In band (%) |   Stress days |   Drainage (mm) |   Oracle match (%) |   Water saving vs B1 (%) |
|:-------------|--------------:|-------------:|--------------:|--------------:|----------------:|-------------------:|-------------------------:|
| B1_fixed     |         140   |        600   |           1.6 |           0   |           426.7 |               66.7 |                      0   |
| B2_rules     |          14.7 |        181.8 |          56   |           3   |            29.9 |               87.5 |                     69.7 |
| B3_mdp_no_bn |          23   |        220.9 |          44.8 |           0.1 |            61.5 |               90.3 |                     63.2 |
| AquaWise     |           5.9 |        152.5 |          76   |           0.7 |             7.5 |               93   |                     74.6 |
| Oracle       |           4   |        133.4 |          84.5 |           3.3 |             3.3 |              100   |                     77.8 |

## Table 2: by noise level

| policy       | noise   |   Cost/season |   Water (mm) |   In band (%) |   Stress days |   Drainage (mm) |   Oracle match (%) |
|:-------------|:--------|--------------:|-------------:|--------------:|--------------:|----------------:|-------------------:|
| B1_fixed     | high    |         140   |        600   |           1.6 |           0   |           426.7 |               66.7 |
| B1_fixed     | low     |         140   |        600   |           1.6 |           0   |           426.7 |               66.7 |
| B1_fixed     | none    |         140   |        600   |           1.6 |           0   |           426.7 |               66.7 |
| B2_rules     | high    |          27.7 |        241.8 |          28.2 |           0.6 |            73.6 |               86.1 |
| B2_rules     | low     |           8.7 |        167.8 |          60   |           1.4 |            12.8 |               89.6 |
| B2_rules     | none    |           7.5 |        135.8 |          79.8 |           6.8 |             3.5 |               86.8 |
| B3_mdp_no_bn | high    |          52.6 |        323.9 |          15.6 |           0.1 |           153.5 |               85.7 |
| B3_mdp_no_bn | low     |          11.5 |        187.7 |          36.9 |           0.1 |            25.4 |               91.5 |
| B3_mdp_no_bn | none    |           4.7 |        151.2 |          81.8 |           0   |             5.7 |               93.6 |
| AquaWise     | high    |           7.6 |        154   |          70   |           1.7 |             9.7 |               91.9 |
| AquaWise     | low     |           5.3 |        152.1 |          76.3 |           0.4 |             6.9 |               93.3 |
| AquaWise     | none    |           4.8 |        151.3 |          81.8 |           0   |             5.8 |               93.7 |
| Oracle       | high    |           4   |        133.4 |          84.5 |           3.3 |             3.3 |              100   |
| Oracle       | low     |           4   |        133.4 |          84.5 |           3.3 |             3.3 |              100   |
| Oracle       | none    |           4   |        133.4 |          84.5 |           3.3 |             3.3 |              100   |

## Table 3: difficult case, cost per season at high noise

| policy       |   high noise |   high noise + 20 % missing |
|:-------------|-------------:|----------------------------:|
| B1_fixed     |        140   |                       140   |
| B2_rules     |         27.7 |                        31.4 |
| B3_mdp_no_bn |         52.6 |                        42   |
| AquaWise     |          7.6 |                         8   |
| Oracle       |          4   |                         4   |

AquaWise decision time: 0.31 ms per day.

## MDP policy from value iteration (high noise level, mm of water per state)

```
very dry  rain-bin 0: stage0 30  stage1 30  stage2 30
very dry  rain-bin 1: stage0 30  stage1 30  stage2 30
very dry  rain-bin 2: stage0 30  stage1 30  stage2 30
dry       rain-bin 0: stage0 20  stage1 30  stage2 20
dry       rain-bin 1: stage0 20  stage1 20  stage2 20
dry       rain-bin 2: stage0 20  stage1 20  stage2 20
optimal   rain-bin 0: stage0  0  stage1  0  stage2  0
optimal   rain-bin 1: stage0  0  stage1  0  stage2  0
optimal   rain-bin 2: stage0  0  stage1  0  stage2  0
wet       rain-bin 0: stage0  0  stage1  0  stage2  0
wet       rain-bin 1: stage0  0  stage1  0  stage2  0
wet       rain-bin 2: stage0  0  stage1  0  stage2  0
very wet  rain-bin 0: stage0  0  stage1  0  stage2  0
very wet  rain-bin 1: stage0  0  stage1  0  stage2  0
very wet  rain-bin 2: stage0  0  stage1  0  stage2  0
```
