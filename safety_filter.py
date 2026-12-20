"""
safety_filter.py - rule-based safety layer (4 of 4).

The MDP works on 45 coarse states, so it cannot see everything. These rules use
the full belief from the Bayesian network and can only make the action safer.
They are checked in this order:

  R1 Drought guard : if P(stress now) > 0.8, or P(stress tonight with no water) > 0.8,
                     irrigate at least 10 mm. Stress costs far more than water.
  R2 Rain skip     : if rain is very likely (P > 0.8) and the crop is safe
                     (P(stress tonight with no water) < 0.2), irrigate 0 mm.
                     This can undo R1 only when the expected rain alone is
                     enough to lift the soil out of stress by tonight.
  R3 Overflow cap  : never irrigate more than fits below field capacity
                     (expected moisture + mm/4 - expected ET). Water above field
                     capacity drains away and is wasted. If the soil is already
                     believed to be at field capacity, this gives 0 mm.
The result is always one of ACTIONS_MM.
"""
from config import CROPS, ACTIONS_MM, MM_PER_PCT

STRESS_LIMIT = 0.8   # R1: act when we are at least 80 % sure of stress
RAIN_LIMIT = 0.8     # R2: skip when we are at least 80 % sure of rain
SAFE_LIMIT = 0.2     # R2: ... and at most 20 % worried about stress


def apply(action, belief, obs, crop):
    c = CROPS[crop]
    p_tonight = belief.get("p_stress_tonight_if_dry", belief["p_stress"])

    # R1 drought guard
    if belief["p_stress"] > STRESS_LIMIT or p_tonight > STRESS_LIMIT:
        action = max(action, 10)

    # R2 rain skip
    if belief["p_rain"] > RAIN_LIMIT and p_tonight < SAFE_LIMIT:
        action = 0

    # R3 overflow cap: largest action that keeps the expected moisture at or below field capacity
    et = obs["et0_mm"] * c["kc"][obs["stage"]]
    room_mm = (c["field_capacity"] - belief["moisture_mean"]) * MM_PER_PCT + et
    fits = [a for a in ACTIONS_MM if a <= max(room_mm, 0.0)]
    action = min(action, max(fits) if fits else 0)

    return action
