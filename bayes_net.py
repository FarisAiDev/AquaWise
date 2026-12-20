"""
bayes_net.py - the Bayesian network (1 of 4): noisy evidence -> belief.

Network, rebuilt every day (a dynamic Bayesian network):

    Regime(t-1) --> Regime(t) --> Temp(t), Humidity(t)
                         |
                         v
                      Rain(t) --> Forecast(t)

    Moisture(t-1), Action(t-1), Rain(t-1) --> Moisture(t) --> Sensor(t)

Hidden nodes : Regime (dry_hot / rainy), Rain today (yes / no),
               TrueMoisture (0.5 % grid from 0 to 60 %).
Evidence     : Sensor reading, rain Forecast, Temperature, Humidity.
               A missing reading or forecast (None) is simply not observed.

Inference is exact: we enumerate every value of the hidden nodes with numpy.
Moisture today does not depend on rain today (rain arrives after the
reading), so the posterior splits into two small, exact parts:
    P(Moisture | sensor, history)  and  P(Regime, Rain | forecast, temp, humidity).
"""
import math
import numpy as np
from config import CROPS, REGIMES, MM_PER_PCT, MAX_MOISTURE, RAIN_DAY_MM

GRID_STEP = 0.5
GRID = np.arange(0.0, MAX_MOISTURE + GRID_STEP / 2, GRID_STEP)   # 121 moisture values
REGIME_NAMES = list(REGIMES)                                    # ["dry_hot", "rainy"]
REGIME_STAY = 0.95       # P(weather regime is the same as yesterday)
PROCESS_SD = 0.5         # model error in the daily water balance (% points)
MIN_SENSOR_SD = 0.25     # keeps the "none" noise level numerically safe
RAIN_POINTS = 8          # rain amount on a rain day, split into 8 equal-probability values


def _rain_amounts(mean_mm):
    """8 equally likely rain amounts (mm) for a rain day: 2 mm + exponential, max 40 mm."""
    q = (np.arange(RAIN_POINTS) + 0.5) / RAIN_POINTS
    return np.minimum(40.0, RAIN_DAY_MM - (mean_mm - RAIN_DAY_MM) * np.log(1 - q))


def _normal_pdf(x, mean, sd):
    return np.exp(-0.5 * ((x - mean) / sd) ** 2) / sd


def _normal_cdf(z):
    return 0.5 * (1.0 + np.array([math.erf(v / math.sqrt(2)) for v in np.ravel(z)]))


class BayesianNetwork:
    def __init__(self, crop, sensor_sigma, forecast_error):
        self.crop_name = crop
        self.crop = CROPS[crop]
        self.sigma = max(sensor_sigma, MIN_SENSOR_SD)
        self.f_err = forecast_error
        c = self.crop
        # CPTs built once
        self.p_rain_given_regime = np.array([REGIMES[r]["rain_prob"] for r in REGIME_NAMES])
        self.regime_trans = np.array([[REGIME_STAY, 1 - REGIME_STAY],
                                      [1 - REGIME_STAY, REGIME_STAY]])
        self.rain_mm = {r: _rain_amounts(REGIMES[r]["rain_mean"]) for r in REGIME_NAMES}
        # ks: how much of the full ET the crop can take at each moisture (dry soil -> less)
        self.ks = np.clip((GRID - c["wilting"]) / (c["band_low"] - c["wilting"]), 0.0, 1.0)
        self.fc_idx = int(round(c["field_capacity"] / GRID_STEP))
        # Gaussian kernel for the process noise
        k = np.arange(-4, 5) * GRID_STEP
        self.kernel = _normal_pdf(k, 0.0, PROCESS_SD)
        self.kernel /= self.kernel.sum()
        # day-0 prior: flat between wilting point and field capacity
        # (the water balance never takes soil below wilting, and never above field capacity)
        self.flat = ((GRID >= c["wilting"]) & (GRID <= c["field_capacity"])).astype(float)
        self.flat /= self.flat.sum()

    # ------------------------------------------------------------ prediction step
    def predict(self, dist, action_mm, et0_mm, stage, p_rain, p_regime):
        """P(moisture tomorrow) from P(moisture today), the irrigation, ET and rain belief."""
        c = self.crop
        et = et0_mm * c["kc"][stage] * self.ks
        base = GRID + (action_mm - et) / MM_PER_PCT          # no-rain outcome per grid value
        out = np.zeros_like(GRID)
        self._deposit(out, base, dist * (1 - p_rain))
        w = p_regime * self.p_rain_given_regime                # P(regime | it rained)
        w = w / w.sum()
        for r, wr in zip(REGIME_NAMES, w):                     # rain outcomes, mixed over regimes
            for mm in self.rain_mm[r]:
                self._deposit(out, base + mm / MM_PER_PCT, dist * p_rain * wr / RAIN_POINTS)
        # model error: blur, and fold anything above field capacity back onto it (drainage)
        out = np.convolve(out, self.kernel, mode="same")
        out[self.fc_idx] += out[self.fc_idx + 1:].sum()
        out[self.fc_idx + 1:] = 0.0
        return out / out.sum()

    def _deposit(self, out, values, mass):
        """Add probability mass at continuous moisture values onto the grid (linear split)."""
        v = np.clip(values, 0.0, self.crop["field_capacity"]) / GRID_STEP
        lo = np.floor(v).astype(int)
        w = v - lo
        hi = np.minimum(lo + 1, len(GRID) - 1)
        np.add.at(out, lo, mass * (1 - w))
        np.add.at(out, hi, mass * w)

    # ------------------------------------------------------------ evidence
    def _sensor_likelihood(self, reading):
        """P(reading | true moisture). Readings are clipped to 0..60, so the ends are censored."""
        if reading >= MAX_MOISTURE:
            return 1.0 - _normal_cdf((MAX_MOISTURE - GRID) / self.sigma)
        if reading <= 0.0:
            return _normal_cdf((0.0 - GRID) / self.sigma)
        return _normal_pdf(reading, GRID, self.sigma)

    def _weather_posterior(self, obs, prev_p_regime):
        """Exact enumeration over (Regime, Rain). Returns P(regime), P(rain today)."""
        prior = self.regime_trans.T @ prev_p_regime                     # Regime(t-1) -> Regime(t)
        lik_regime = np.array([
            _normal_pdf(obs["temp"], REGIMES[r]["temp_mean"], REGIMES[r]["temp_sd"]) *
            _normal_pdf(obs["humidity"], REGIMES[r]["rh_mean"], REGIMES[r]["rh_sd"])
            for r in REGIME_NAMES])
        # joint[regime, rain]  with rain index 0 = no, 1 = yes
        pr = self.p_rain_given_regime
        joint = (prior * lik_regime)[:, None] * np.stack([1 - pr, pr], axis=1)
        f = obs["rain_forecast"]
        if f is not None:                                                # Forecast | Rain
            joint *= np.array([self.f_err if f == 1 else 1 - self.f_err,
                               1 - self.f_err if f == 1 else self.f_err])
        joint /= joint.sum()
        return joint.sum(axis=1), float(joint[:, 1].sum())

    # ------------------------------------------------------------ main entry
    def infer(self, obs, prev_belief=None, last_action=None):
        c = self.crop
        if prev_belief is None:                                          # day 0
            prior = self.flat
            prev_p_regime = np.array([0.5, 0.5])
        else:
            prev_p_regime = prev_belief["p_regime"]
            prior = self.predict(prev_belief["moisture_dist"], last_action,
                                 prev_belief["et0_mm"], prev_belief["stage"],
                                 prev_belief["p_rain"], prev_p_regime)

        post = prior.copy()
        if obs["sensor_moisture"] is not None:                          # Sensor | TrueMoisture
            post *= self._sensor_likelihood(obs["sensor_moisture"])
        if post.sum() <= 1e-300:                                         # reading impossible under prior
            post = prior + 1e-12 * self.flat
        post /= post.sum()

        p_regime, p_rain = self._weather_posterior(obs, prev_p_regime)
        mean = float(post @ GRID)
        std = float(math.sqrt(max(0.0, post @ (GRID - mean) ** 2)))
        # what tonight looks like if we do NOT irrigate (used by the safety filter)
        tonight = self.predict(post, 0, obs["et0_mm"], obs["stage"], p_rain, p_regime)
        return {
            "moisture_mean": mean,
            "moisture_std": std,
            "p_stress": float(post[GRID < c["band_low"]].sum()),
            "p_rain": p_rain,
            "moisture_dist": post,
            "p_regime": p_regime,
            "p_stress_tonight_if_dry": float(tonight[GRID < c["band_low"]].sum()),
            # kept so tomorrow's prior can be predicted from today
            "et0_mm": obs["et0_mm"],
            "stage": obs["stage"],
        }
