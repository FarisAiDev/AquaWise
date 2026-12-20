"""
simulator.py - the farm simulator (daily water balance).   [AI-written support code]

    new moisture = moisture + (irrigation + rain - ET - drainage) / MM_PER_PCT

The agent NEVER sees the true moisture or the true rain. It only gets the dict
returned by observe(): a noisy soil reading, a noisy rain forecast, and exact
temperature / humidity. A reading or forecast can be None (missing data).

Weather depends only on (seed, scenario), so every policy and every noise level
sees the SAME weather for the same seed. This makes comparisons fair.
"""
import numpy as np
from config import (CROPS, NOISE_LEVELS, SCENARIOS, REGIMES, ACTIONS_MM,
                    SEASON_DAYS, MM_PER_PCT, RAIN_DAY_MM, MAX_MOISTURE,
                    et0_mm, et_level, stage_of_day, step_cost)


class FarmSimulator:
    def __init__(self, crop, scenario, noise_level, seed,
                 days=SEASON_DAYS, sensor_missing=0.0):
        self.crop_name = crop
        self.crop = CROPS[crop]
        self.days = days
        self.day = 0
        sc = SCENARIOS[scenario]
        noise = NOISE_LEVELS[noise_level]
        s_idx = list(SCENARIOS).index(scenario)
        n_idx = list(NOISE_LEVELS).index(noise_level)

        wrng = np.random.default_rng([seed, s_idx])         # weather stream
        nrng = np.random.default_rng([seed, s_idx, n_idx, 1])  # noise stream
        self._make_weather(wrng, sc)
        self.moisture = float(wrng.uniform(self.crop["band_low"],
                                           self.crop["band_high"]))

        # noise is pre-drawn, so it does not depend on the actions taken
        self._sensor_noise = nrng.normal(0.0, noise["sensor_sigma"], days)
        self._forecast_flip = nrng.random(days) < noise["forecast_error"]
        self._forecast_missing = nrng.random(days) < sc["forecast_missing"]
        self._sensor_missing = nrng.random(days) < sensor_missing

    # ------------------------------------------------------------ weather
    def _make_weather(self, rng, sc):
        n = self.days
        regimes = sc["regimes"]
        block = sc.get("block_days", n)
        self.temp = np.zeros(n)
        self.humidity = np.zeros(n)
        self.rain_mm = np.zeros(n)
        choice = regimes[0]
        for t in range(n):
            if t % block == 0:
                choice = regimes[int(rng.integers(len(regimes)))]
            r = REGIMES[choice]
            self.temp[t] = rng.normal(r["temp_mean"], r["temp_sd"])
            self.humidity[t] = np.clip(rng.normal(r["rh_mean"], r["rh_sd"]), 10, 95)
            rains = rng.random() < r["rain_prob"]
            amount = min(40.0, RAIN_DAY_MM + rng.exponential(r["rain_mean"] - RAIN_DAY_MM))
            self.rain_mm[t] = amount if rains else 0.0
        self.et0 = np.array([et0_mm(a, b) for a, b in zip(self.temp, self.humidity)])

    # ------------------------------------------------------------ what the agent sees
    @property
    def done(self):
        return self.day >= self.days

    def observe(self):
        t = self.day
        reading = None
        if not self._sensor_missing[t]:
            reading = float(np.clip(self.moisture + self._sensor_noise[t], 0.0, MAX_MOISTURE))
        forecast = None
        if not self._forecast_missing[t]:
            rain_today = self.rain_mm[t] >= RAIN_DAY_MM
            forecast = int(rain_today != bool(self._forecast_flip[t]))
        return {
            "day": t,
            "stage": stage_of_day(t),
            "sensor_moisture": reading,      # noisy, % (or None)
            "rain_forecast": forecast,       # 1 = rain expected, 0 = no rain (or None)
            "temp": float(self.temp[t]),
            "humidity": float(self.humidity[t]),
            "et0_mm": float(self.et0[t]),
            "et_level": et_level(self.et0[t]),   # 0 low / 1 medium / 2 high
        }

    # ------------------------------------------------------------ physics
    def _transition(self, irrigation_mm):
        """Pure function: what would happen today if we irrigate this much."""
        t, c = self.day, self.crop
        m = self.moisture
        kc = c["kc"][stage_of_day(t)]
        # dry soil limits ET (water stress), so moisture never falls below wilting
        ks = min(1.0, max(0.0, (m - c["wilting"]) / (c["band_low"] - c["wilting"])))
        et = self.et0[t] * kc * ks
        new = m + (irrigation_mm + self.rain_mm[t] - et) / MM_PER_PCT
        drainage = 0.0
        if new > c["field_capacity"]:
            drainage = (new - c["field_capacity"]) * MM_PER_PCT
            new = c["field_capacity"]
        new = max(new, 0.0)
        stress = max(0.0, c["band_low"] - new)
        return dict(new_moisture=new, et_mm=et, drainage_mm=drainage, stress=stress,
                    cost=step_cost(irrigation_mm, stress, drainage))

    def oracle_action(self):
        """Best action with PERFECT information (true moisture, true rain today).
        One-day look-ahead that minimises the daily cost; ties go to less water."""
        costs = [self._transition(a)["cost"] for a in ACTIONS_MM]
        return ACTIONS_MM[int(np.argmin(costs))]

    def step(self, irrigation_mm):
        info = self._transition(irrigation_mm)
        self.moisture = info["new_moisture"]
        c = self.crop
        info.update(irrigation_mm=irrigation_mm,
                    rain_mm=float(self.rain_mm[self.day]),
                    in_band=bool(c["band_low"] <= self.moisture <= c["band_high"]))
        self.day += 1
        return info
