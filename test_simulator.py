"""Quick checks that the simulator and the four agent modules behave.   python test_simulator.py"""
import numpy as np
import bayes_net, discretizer, mdp_policy, safety_filter
from config import CROPS, ACTIONS_MM
from simulator import FarmSimulator
from policies import make_policy
from evaluate import run_season


def test_same_seed_same_world():
    a = FarmSimulator("wheat", "mixed", "high", 4)
    b = FarmSimulator("wheat", "mixed", "high", 4)
    assert np.allclose(a.rain_mm, b.rain_mm) and a.observe() == b.observe()


def test_weather_same_across_noise_levels():
    a = FarmSimulator("wheat", "mixed", "none", 4)
    b = FarmSimulator("wheat", "mixed", "high", 4)
    assert np.allclose(a.rain_mm, b.rain_mm) and np.allclose(a.temp, b.temp)


def test_moisture_stays_physical():
    c = CROPS["wheat"]
    for scenario in ["dry_hot", "rainy", "mixed"]:
        sim = FarmSimulator("wheat", scenario, "low", 1)
        while not sim.done:
            sim.step(ACTIONS_MM[sim.day % 4])
            assert 0 <= sim.moisture <= c["field_capacity"] + 1e-9


def test_oracle_is_good():
    for scenario in ["dry_hot", "rainy", "mixed"]:
        sim = FarmSimulator("wheat", scenario, "none", 2)
        m = run_season(make_policy("Oracle", "wheat", "none"), sim)
        assert m["days_in_band_pct"] > 60, (scenario, m)


def test_belief_is_a_probability():
    bn = bayes_net.BayesianNetwork("wheat", 10.0, 0.3)
    sim = FarmSimulator("wheat", "mixed", "high", 5, sensor_missing=0.3)
    belief, action = None, None
    while not sim.done:
        belief = bn.infer(sim.observe(), belief, action)
        assert abs(belief["moisture_dist"].sum() - 1) < 1e-9
        assert 0 <= belief["p_stress"] <= 1 and 0 <= belief["p_rain"] <= 1
        action = 10
        sim.step(action)


def test_belief_tracks_truth_without_noise():
    bn = bayes_net.BayesianNetwork("wheat", 0.0, 0.0)
    sim = FarmSimulator("wheat", "dry_hot", "none", 1)
    b = bn.infer(sim.observe())
    assert abs(b["moisture_mean"] - sim.moisture) < 0.5


def test_states_and_actions_are_valid():
    for s in range(discretizer.N_STATES):
        assert discretizer.encode(*discretizer.decode(s)) == s
    policy = mdp_policy.solve("wheat", "high")
    assert len(policy) == discretizer.N_STATES
    assert all(mdp_policy.get_action(policy, s) in ACTIONS_MM for s in range(discretizer.N_STATES))


def test_safety_filter_rules():
    obs = {"et0_mm": 4.0, "stage": 1}
    dry = {"moisture_mean": 15.0, "p_stress": 0.99, "p_rain": 0.1}
    full = {"moisture_mean": 40.0, "p_stress": 0.0, "p_rain": 0.1}
    assert safety_filter.apply(0, dry, obs, "wheat") >= 10          # R1 drought guard
    assert safety_filter.apply(30, full, obs, "wheat") == 0         # R3 overflow cap


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok  ", name)
