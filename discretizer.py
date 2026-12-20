"""
discretizer.py - belief -> one of 45 MDP states (2 of 4).

STATE SPACE = 5 moisture bins x 3 rain-belief bins x 3 growth stages = 45.

Moisture bins (edges come from the crop, so they work for wheat and tomato):
    0 very dry : below (wilting + band_low) / 2
    1 dry      : up to band_low + LOW_MARGIN   (stressed, or close to it)
    2 optimal  : up to band_high
    3 wet      : up to (band_high + field_capacity) / 2
    4 very wet : above that (near field capacity, water will drain)
Bin 1 reaches LOW_MARGIN points INTO the optimal band on purpose: at the low
edge of the band one hot day can push the crop into stress, so the MDP must be
able to see "almost dry" as its own state and water before stress starts.

Rain bins use the Bayesian network's P(rain today): low / unsure / likely.

We bin the posterior MEAN moisture. The mean uses the whole distribution, so a
wide, uncertain belief is not pushed into one bin by a single noisy peak.
"""
from config import CROPS

N_MOISTURE, N_RAIN, N_STAGES = 5, 3, 3
N_STATES = N_MOISTURE * N_RAIN * N_STAGES   # 45
LOW_MARGIN = 3.0                             # % points above band_low still counted as "dry"
RAIN_EDGES = (0.33, 0.66)                    # P(rain) thresholds


def moisture_edges(crop):
    c = CROPS[crop]
    return ((c["wilting"] + c["band_low"]) / 2,
            c["band_low"] + LOW_MARGIN,
            c["band_high"],
            (c["band_high"] + c["field_capacity"]) / 2)


def encode(m_bin, r_bin, stage):
    """(moisture bin 0-4, rain bin 0-2, stage 0-2) -> state index 0-44."""
    return (m_bin * N_RAIN + r_bin) * N_STAGES + stage


def decode(state):
    """state index 0-44 -> (moisture bin, rain bin, stage)."""
    stage = state % N_STAGES
    r_bin = (state // N_STAGES) % N_RAIN
    m_bin = state // (N_STAGES * N_RAIN)
    return m_bin, r_bin, stage


def moisture_bin(moisture, crop):
    return sum(moisture >= e for e in moisture_edges(crop))


def rain_bin(p_rain):
    return sum(p_rain >= e for e in RAIN_EDGES)


def to_state(belief, stage, crop="wheat"):
    return encode(moisture_bin(belief["moisture_mean"], crop),
                  rain_bin(belief["p_rain"]), stage)
