"""
policies.py - Defines baseline irrigation policies and the perfect-information oracle.

Every policy has  reset(sim)  and  act(obs) -> irrigation in mm.
Only the Oracle is allowed to look at the simulator's true state.
"""
from config import CROPS
import discretizer, mdp_policy, safety_filter
from agent import AquaWiseAgent

POLICY_NAMES = ["B1_fixed", "B2_rules", "B3_mdp_no_bn", "AquaWise", "Oracle"]


class Policy:
    name = "policy"

    def reset(self, sim=None):
        pass


class FixedSchedule(Policy):
    """B1: 20 mm every 3 days, ignores soil and weather."""
    name = "B1_fixed"

    def act(self, obs):
        return 20 if obs["day"] % 3 == 0 else 0


class RuleOnly(Policy):
    """B2: threshold on the raw noisy soil reading (no probabilities)."""
    name = "B2_rules"

    def __init__(self, crop):
        self.low = CROPS[crop]["band_low"]
        self.last = None

    def reset(self, sim=None):
        self.last = None

    def act(self, obs):
        r = obs["sensor_moisture"]
        if r is None:
            r = self.last            # reuse the last reading we had
        else:
            self.last = r
        if r is None:
            return 10                # nothing known yet
        return 20 if r < self.low else 0


def raw_belief(obs, crop):
    """A 'belief' built straight from the raw noisy evidence (no Bayesian network)."""
    c = CROPS[crop]
    r = obs["sensor_moisture"]
    mean = r if r is not None else (c["band_low"] + c["band_high"]) / 2
    f = obs["rain_forecast"]
    return {"moisture_mean": mean, "moisture_std": 0.0,
            "p_stress": 1.0 if mean < c["band_low"] else 0.0,
            "p_rain": 0.5 if f is None else float(f)}


class MDPNoBN(Policy):
    """B3 (ablation): same discretizer, MDP and safety filter as AquaWise,
    but the Bayesian network is replaced by the raw noisy reading."""
    name = "B3_mdp_no_bn"

    def __init__(self, crop, noise_level):
        self.crop = crop
        self.table = mdp_policy.solve(crop, noise_level)

    def act(self, obs):
        belief = raw_belief(obs, self.crop)
        state = discretizer.to_state(belief, obs["stage"], self.crop)
        action = mdp_policy.get_action(self.table, state)
        return safety_filter.apply(action, belief, obs, self.crop)


class Oracle(Policy):
    """Upper bound: sees the true moisture and today's true rain."""
    name = "Oracle"

    def reset(self, sim=None):
        self.sim = sim

    def act(self, obs):
        return self.sim.oracle_action()


def make_policy(name, crop, noise_level):
    if name == "B1_fixed":
        return FixedSchedule()
    if name == "B2_rules":
        return RuleOnly(crop)
    if name == "B3_mdp_no_bn":
        return MDPNoBN(crop, noise_level)
    if name == "AquaWise":
        return AquaWiseAgent(crop, noise_level)
    if name == "Oracle":
        return Oracle()
    raise ValueError(f"unknown policy {name}")
