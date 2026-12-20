"""
config.py - Defines shared configuration settings and constants for AquaWise.

IMPORTANT: the poster does not give crop thresholds, ET values, rain amounts or
reward weights, so every number below is an ASSUMPTION chosen to make the
simulation reasonable. You may change them. If you justify them with a source in
the report, only cite papers you have really opened.
"""

# ---------------------------------------------------------------- basics
ACTIONS_MM = [0, 10, 20, 30]      # irrigation choices (mm of water per day)
SEASON_DAYS = 90
STAGE_LENGTHS = (25, 40, 25)      # days in growth stage 0 / 1 / 2
ROOT_DEPTH_MM = 400               # root-zone depth
MM_PER_PCT = ROOT_DEPTH_MM / 100  # 1 percentage point of moisture = 4 mm of water
RAIN_DAY_MM = 2.0                 # rain >= 2 mm counts as a "rain day"
MAX_MOISTURE = 60.0               # sensor readings are clipped to 0..60 %

# ---------------------------------------------------------------- crops
# moisture values are volumetric soil moisture in %
#  wilting      : below this the plant cannot extract water
#  band_low/high: the "optimal band" (days in this band count as good days)
#  field_capacity: water above this drains away (wasted)
#  kc           : crop coefficient for growth stage 0 / 1 / 2 (scales ET)
CROPS = {
    "wheat":  dict(wilting=14.0, band_low=24.0, band_high=34.0,
                   field_capacity=40.0, kc=(0.30, 1.15, 0.40)),
    "tomato": dict(wilting=16.0, band_low=26.0, band_high=36.0,
                   field_capacity=42.0, kc=(0.60, 1.15, 0.80)),
}

# ---------------------------------------------------------------- noise levels
# sensor_sigma   : std-dev of the soil sensor error, in moisture % points
# forecast_error : probability that the rain forecast is wrong (flipped)
NOISE_LEVELS = {
    "none": dict(sensor_sigma=0.0,  forecast_error=0.00),
    "low":  dict(sensor_sigma=5.0,  forecast_error=0.15),
    "high": dict(sensor_sigma=10.0, forecast_error=0.30),
}

# ---------------------------------------------------------------- weather
REGIMES = {
    "dry_hot": dict(temp_mean=36, temp_sd=3, rh_mean=25, rh_sd=7,
                    rain_prob=0.04, rain_mean=8),
    "rainy":   dict(temp_mean=26, temp_sd=3, rh_mean=60, rh_sd=8,
                    rain_prob=0.20, rain_mean=8),
}
SCENARIOS = {
    "dry_hot": dict(regimes=["dry_hot"], forecast_missing=0.0),
    "rainy":   dict(regimes=["rainy"],   forecast_missing=0.0),
    # mixed: every 10 days the weather switches randomly between dry and rainy,
    # and 20 % of the forecasts are missing.
    "mixed":   dict(regimes=["dry_hot", "rainy"], block_days=10,
                    forecast_missing=0.20),
}

# ---------------------------------------------------------------- reward / cost
# cost per day = W_WATER*irrigation_mm + W_STRESS*stress + W_WASTE*drainage_mm
# stress = how many % points the soil is below band_low at the end of the day
W_WATER = 0.02
W_STRESS = 1.00
W_WASTE = 0.30


def step_cost(irrigation_mm, stress, drainage_mm):
    return W_WATER * irrigation_mm + W_STRESS * stress + W_WASTE * drainage_mm


# ---------------------------------------------------------------- helpers
def et0_mm(temp_c, humidity_pct):
    """Simple reference evapotranspiration (mm/day) from temperature and humidity."""
    return max(0.5, 0.12 * temp_c * (1.3 - humidity_pct / 100.0))


def et_level(et0):
    """0 = low, 1 = medium, 2 = high evapotranspiration."""
    if et0 < 2.5:
        return 0
    if et0 < 4.0:
        return 1
    return 2


def stage_of_day(day):
    """Growth stage 0 / 1 / 2 for a given day of the season."""
    if day < STAGE_LENGTHS[0]:
        return 0
    if day < STAGE_LENGTHS[0] + STAGE_LENGTHS[1]:
        return 1
    return 2
