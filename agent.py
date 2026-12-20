"""
agent.py - the AquaWise agent that connects YOUR four modules.   [AI-written glue]

each day:  evidence -> belief -> state -> best action -> safety check
"""
from config import NOISE_LEVELS
import bayes_net, discretizer, mdp_policy, safety_filter


class AquaWiseAgent:
    name = "AquaWise"

    def __init__(self, crop, noise_level):
        self.crop = crop
        n = NOISE_LEVELS[noise_level]
        self.bn = bayes_net.BayesianNetwork(crop, n["sensor_sigma"], n["forecast_error"])
        self.table = mdp_policy.solve(crop, noise_level)   # value iteration, offline
        self.reset()

    def reset(self, sim=None):
        self.prev_belief = None
        self.last_action = None
        self.last_belief = None
        self.last_state = None

    def act(self, obs):
        belief = self.bn.infer(obs, self.prev_belief, self.last_action)      # 1 Bayesian network
        state = discretizer.to_state(belief, obs["stage"], self.crop)        # 2 discretizer
        action = mdp_policy.get_action(self.table, state)                    # 3 MDP policy
        action = safety_filter.apply(action, belief, obs, self.crop)         # 4 safety filter
        self.prev_belief, self.last_action = belief, action
        self.last_belief, self.last_state = belief, state
        return action
