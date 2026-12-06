"""NVE conservation metrics, scaled to thermal kinetic energy instead of cohesive energy."""

import numpy as np

from src.science.md import METAL_BOLTZMANN_EV_PER_K

MAX_NVE_THERMAL_ENERGY_FRACTION = .01  # Frozen before the first MD pilot.


def nve_metrics(time_ps, total_energy_eV, start_step, atom_count, target_temperature_K):
    time = np.asarray(time_ps, dtype=float)[start_step:]
    energy = np.asarray(total_energy_eV, dtype=float)[start_step:]
    if (len(time) < 2 or time.shape != energy.shape or not np.isfinite(time).all()
            or not np.isfinite(energy).all() or not np.all(np.diff(time) > 0)
            or atom_count < 2 or not np.isfinite(target_temperature_K) or target_temperature_K <= 0):
        raise ValueError("NVE metrics require finite increasing samples and a positive thermal scale")
    thermal = .5 * (3 * atom_count - 3) * METAL_BOLTZMANN_EV_PER_K * target_temperature_K
    delta = energy - energy[0]
    peak = float(np.max(np.abs(delta)))
    slope = float(np.polyfit(time - time[0], delta, 1)[0])
    return dict(nve_start_time_ps=float(time[0]), nve_duration_ps=float(time[-1] - time[0]),
                nve_initial_total_energy_eV=float(energy[0]), thermal_kinetic_scale_eV=float(thermal),
                nve_peak_energy_deviation_eV=peak, nve_peak_energy_deviation_eV_per_atom=peak / atom_count,
                nve_endpoint_energy_change_eV_per_atom=float(delta[-1] / atom_count),
                nve_fitted_drift_eV_per_atom_per_ps=slope / atom_count,
                nve_peak_fraction_thermal=peak / thermal)
