"""Small-strain energy curvature and explicit 2D/3D unit conventions."""

import numpy as np

EV_PER_A2_TO_N_PER_M = 16.02176634
THICKNESS_M = 0.335e-9
MIN_QUADRATIC_R2 = 0.995
MAX_CUBIC_FRACTION = 0.05
MAX_WINDOW_CURVATURE_CHANGE = 0.05
MAX_STRESS_ENERGY_DIFFERENCE = 0.03


def fit_energy_curve(strains, energies_eV, reference_area_A2: float, reference_energy_eV: float) -> dict[str, float]:
    x, energy = np.asarray(strains, dtype=float), np.asarray(energies_eV, dtype=float)
    if (x.ndim != 1 or energy.shape != x.shape or not 5 <= len(x) <= 9
            or len(np.unique(x)) != len(x) or not np.isfinite(x).all() or not np.isfinite(energy).all()
            or not np.isfinite(reference_area_A2) or reference_area_A2 <= 0 or not np.isfinite(reference_energy_eV)):
        raise ValueError("Elastic fit needs finite distinct strain points, energies and a positive reference area")
    scale = float(np.max(np.abs(x)))
    if scale < 1e-10:
        raise ValueError("Strain window is too small to resolve an energy curvature")
    order = np.argsort(x)
    x, energy = x[order], energy[order]
    t, delta = x / scale, energy - reference_energy_eV
    total = float(np.sum((delta - delta.mean())**2))
    if total < 1e-18:
        raise ValueError("Energy changes do not resolve a curvature")
    q = np.polyfit(t, delta, 2)
    cubic = np.polyfit(t, delta, 3)
    inner = np.polyfit(t[1:-1], delta[1:-1], 2)
    if abs(q[0]) < 1e-25:
        raise ValueError("Quadratic curvature is not numerically resolved")
    fitted = np.polyval(q, t)
    modulus = float(2 * q[0] / scale**2 / reference_area_A2 * EV_PER_A2_TO_N_PER_M)
    return {"Y_2D_N_per_m": modulus, "Y_3D_TPa": modulus / THICKNESS_M / 1e12,
            "thickness_m": THICKNESS_M, "reference_area_A2": float(reference_area_A2),
            "quadratic_coefficient_eV": float(q[0] / scale**2),
            "linear_coefficient_eV": float(q[1] / scale), "offset_eV": float(q[2]),
            "quadratic_R2": float(1 - np.sum((delta - fitted)**2) / total),
            "max_fit_residual_eV": float(np.max(np.abs(delta - fitted))),
            "cubic_energy_fraction": float(abs(cubic[0] / q[0])),
            "inner_window_curvature_change": float(abs(inner[0] / q[0] - 1)),
            "fitted_minimum_strain": float(-q[1] / (2 * q[0]) * scale)}
