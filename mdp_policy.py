"""
mdp_policy.py - the MDP and value iteration (3 of 4).

States  : the 45 belief states from discretizer.py (moisture bin, rain bin, stage).
Actions : ACTIONS_MM = 0 / 10 / 20 / 30 mm.
Reward  : R(s,a) = -(W_WATER*mm + W_STRESS*stress + W_WASTE*drainage), the same
          daily cost that is used to judge the oracle (config.step_cost).

P(s'|s,a) and R(s,a) are estimated by Monte-Carlo sampling of the water-balance
physics (same equations as the simulator), SAMPLES times for every (s, a):
  1. draw a true moisture inside the state's moisture bin (uniform),
  2. draw weather (regime -> temperature, humidity -> ET0) and today's rain,
     where rain matches what the Bayesian network believes in this rain bin
     (see _rain_pool: this is where the noise level enters the model),
  3. apply irrigation, rain and ET -> new moisture, drainage, stress, cost,
  4. tomorrow's state: new moisture bin, next growth stage, next rain bin.
Then value iteration with gamma = 0.95 until the largest change < 1e-6.
"""
import numpy as np
from config import (ACTIONS_MM, CROPS, REGIMES, NOISE_LEVELS, STAGE_LENGTHS,
                    MM_PER_PCT, RAIN_DAY_MM, step_cost)
from discretizer import (N_STATES, N_MOISTURE, N_RAIN, N_STAGES, encode, decode,
                         moisture_edges, RAIN_EDGES)
from bayes_net import REGIME_STAY

SAMPLES = 2000            # Monte-Carlo samples per (state, action)
POOL = 200_000            # samples used to learn what each rain bin means
FORECAST_MISSING = 0.07   # average share of missing forecasts (0 %, 0 %, 20 % over 3 scenarios)
SEED = 2026               # fixed, so the policy is the same on every run
REGIME_NAMES = list(REGIMES)


def _rain_beliefs(regime, f_err, rng):
    """Sample today's rain, a noisy forecast, and the P(rain) the BN would compute.
    Returns (it_rains, rain_bin). Assumes the BN knows the regime (humidity shows it)."""
    pr = np.array([REGIMES[r]["rain_prob"] for r in REGIME_NAMES])[regime]
    rains = rng.random(len(regime)) < pr
    forecast = rains ^ (rng.random(len(regime)) < f_err)
    missing = rng.random(len(regime)) < FORECAST_MISSING
    yes = pr * np.where(forecast, 1 - f_err, f_err)          # P(rain) * P(forecast | rain)
    no = (1 - pr) * np.where(forecast, f_err, 1 - f_err)     # P(no rain) * P(forecast | no rain)
    p = np.where(missing, pr, yes / (yes + no))
    r_bin = (p >= RAIN_EDGES[0]).astype(int) + (p >= RAIN_EDGES[1])
    return rains, r_bin


def _rain_pool(f_err, rng):
    """For each rain bin: which (regime, rain) pairs land in it. Empty bins -> None."""
    regime = rng.integers(len(REGIME_NAMES), size=POOL)
    rains, r_bin = _rain_beliefs(regime, f_err, rng)
    return [(regime[r_bin == b], rains[r_bin == b]) if np.any(r_bin == b) else None
            for b in range(N_RAIN)]


def _sample_weather(r_bin, pool, rng, n):
    """Regime and rain for n samples of a state in rain bin r_bin."""
    if pool[r_bin] is None:                       # bin never happens at this noise level
        regime = rng.integers(len(REGIME_NAMES), size=n)
        rains = rng.random(n) < (r_bin + 0.5) / N_RAIN
        return regime, rains
    reg, rain = pool[r_bin]
    idx = rng.integers(len(reg), size=n)
    return reg[idx], rain[idx]


def build_model(crop, noise_level="low", samples=SAMPLES, seed=SEED):
    """Monte-Carlo estimate of P[s, a, s'] and R[s, a]."""
    c = CROPS[crop]
    f_err = NOISE_LEVELS[noise_level or "low"]["forecast_error"]
    rng = np.random.default_rng(seed)
    pool = _rain_pool(f_err, rng)
    e = moisture_edges(crop)
    bounds = [c["wilting"], *e, c["field_capacity"]]          # 6 bounds -> 5 moisture bins
    reg = [REGIMES[r] for r in REGIME_NAMES]
    n_a = len(ACTIONS_MM)
    P = np.zeros((N_STATES, n_a, N_STATES))
    R = np.zeros((N_STATES, n_a))

    for s in range(N_STATES):
        m_bin, r_bin, stage = decode(s)
        for a, mm in enumerate(ACTIONS_MM):
            n = samples
            m = rng.uniform(bounds[m_bin], bounds[m_bin + 1], n)
            regime, rains = _sample_weather(r_bin, pool, rng, n)
            temp = rng.normal([reg[i]["temp_mean"] for i in regime], [reg[i]["temp_sd"] for i in regime])
            hum = np.clip(rng.normal([reg[i]["rh_mean"] for i in regime],
                                     [reg[i]["rh_sd"] for i in regime]), 10, 95)
            et0 = np.maximum(0.5, 0.12 * temp * (1.3 - hum / 100.0))
            rain_mean = np.array([reg[i]["rain_mean"] for i in regime])
            amount = np.minimum(40.0, RAIN_DAY_MM + rng.exponential(rain_mean - RAIN_DAY_MM))
            rain_mm = np.where(rains, amount, 0.0)
            # same water balance as the simulator
            ks = np.clip((m - c["wilting"]) / (c["band_low"] - c["wilting"]), 0.0, 1.0)
            new = m + (mm + rain_mm - et0 * c["kc"][stage] * ks) / MM_PER_PCT
            drainage = np.maximum(0.0, new - c["field_capacity"]) * MM_PER_PCT
            new = np.clip(new, 0.0, c["field_capacity"])
            stress = np.maximum(0.0, c["band_low"] - new)
            R[s, a] = -np.mean(step_cost(mm, stress, drainage))
            # next state
            next_m = np.searchsorted(e, new, side="right")
            if stage < N_STAGES - 1:
                next_stage = stage + (rng.random(n) < 1.0 / STAGE_LENGTHS[stage])
            else:
                next_stage = np.full(n, stage)
            switch = rng.random(n) >= REGIME_STAY
            next_regime = np.where(switch, 1 - regime, regime)
            _, next_r = _rain_beliefs(next_regime, f_err, rng)
            nxt = (next_m * N_RAIN + next_r) * N_STAGES + next_stage
            P[s, a] = np.bincount(nxt, minlength=N_STATES) / n
    return P, R


def value_iteration(P, R, gamma=0.95, tol=1e-6, max_iter=10_000):
    """V(s) = max_a [ R(s,a) + gamma * sum_s' P(s'|s,a) V(s') ]. Returns V, Q, iterations."""
    V = np.zeros(P.shape[0])
    for it in range(1, max_iter + 1):
        Q = R + gamma * P @ V
        V_new = Q.max(axis=1)
        if np.max(np.abs(V_new - V)) < tol:
            return V_new, Q, it
        V = V_new
    return V, Q, max_iter


def solve(crop, noise_level=None, gamma=0.95):
    """Run value iteration once and return policy: array of N_STATES action indices."""
    P, R = build_model(crop, noise_level)
    _, Q, _ = value_iteration(P, R, gamma)
    return np.argmax(Q, axis=1)          # ties go to the first (smaller) action


def get_action(policy, state):
    """Look up the irrigation amount (mm) for a state."""
    return ACTIONS_MM[int(policy[state])]


def describe(policy, crop="wheat"):
    """Policy as a readable table (for the report)."""
    names = ["very dry", "dry", "optimal", "wet", "very wet"]
    rows = []
    for m in range(N_MOISTURE):
        for r in range(N_RAIN):
            mm = [ACTIONS_MM[policy[encode(m, r, st)]] for st in range(N_STAGES)]
            rows.append(f"{names[m]:9s} rain-bin {r}: stage0 {mm[0]:2d}  stage1 {mm[1]:2d}  stage2 {mm[2]:2d}")
    return "\n".join(rows)
