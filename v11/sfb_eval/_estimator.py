"""Causal size and looming distance estimator for v12."""

from dataclasses import dataclass
from math import isfinite

import numpy as np


DISTANCE_GRID_R = (0.05, 12.0, 90)
MIN_PIXELS = 400
PRIOR_WEIGHTS = (0.3, 1.0, 3.0)
WINDOWS = (4, 6, 10, None)
THRESHOLDS_R = tuple(i / 10 for i in range(2, 31))


@dataclass(frozen=True)
class Estimate:
    frame: int
    distance_m: float
    observations: int


def estimates(areas, odometry_m, first_yes, radius_m, log_size_prior, n0, window,
              *, min_pixels=MIN_PIXELS):
    """Yield estimates using the current and most recent eligible observations.

    Area can be a mask pixel count or a box area as long as calibration uses
    the same definition. The estimator never receives evaluation distances.
    """
    areas = np.asarray(areas, dtype=float)
    odometry = np.asarray(odometry_m, dtype=float)
    if (areas.ndim != 1 or areas.shape != odometry.shape
            or not np.isfinite(areas).all() or np.any(areas < 0)
            or not np.isfinite(odometry).all() or np.any(np.diff(odometry) < 0)):
        raise ValueError("Expected aligned, finite areas and nondecreasing odometry")
    if (not all(map(isfinite, (radius_m, log_size_prior, n0, min_pixels)))
            or radius_m <= 0 or n0 <= 0 or min_pixels <= 0
            or (window is not None and (type(window) is not int or window < 1))):
        raise ValueError("Invalid estimator configuration")
    if first_yes is None:
        return
    if type(first_yes) is not int or not 0 <= first_yes < len(areas):
        raise ValueError("First Yes is outside the route")
    distances = (np.geomspace(*DISTANCE_GRID_R) * radius_m)[:, None]
    eligible = np.flatnonzero(areas[first_yes:] >= min_pixels) + first_yes
    log_sizes = np.log(np.sqrt(areas[eligible]))
    for i, frame in enumerate(eligible):
        start = 0 if window is None else max(0, i + 1 - window)
        use = slice(start, i + 1)
        deltas = odometry[frame] - odometry[eligible[use]]
        implied_log_sizes = log_sizes[use] + np.log(distances + deltas)
        count = i + 1 - start
        fitted_log_size = (implied_log_sizes.sum(axis=1) + n0 * log_size_prior) / (count + n0)
        residual = implied_log_sizes - fitted_log_size[:, None]
        cost = (residual ** 2).sum(axis=1) + n0 * (fitted_log_size - log_size_prior) ** 2
        yield Estimate(int(frame), float(distances[np.argmin(cost), 0]), count)


def stop_frame(sequence, radius_m, c):
    """Return the first frame strictly below cR, or None on no early stop."""
    if not isfinite(radius_m) or not isfinite(c) or radius_m <= 0 or c <= 0:
        raise ValueError("Invalid stop threshold")
    return next((item.frame for item in sequence if item.distance_m < c * radius_m), None)
