import numpy as np

def road_load(speed_mps, mass_kg, rho, cd, frontal_area, crr, grade_percent=0.0):
    """Longitudinal road loads. Positive grade_percent means uphill."""
    aero = 0.5 * rho * cd * frontal_area * speed_mps**2
    rolling = crr * mass_kg * 9.80665 * np.cos(np.arctan(grade_percent / 100.0))
    grade = mass_kg * 9.80665 * np.sin(np.arctan(grade_percent / 100.0))
    return aero, rolling, grade

def engine_power_curve(speed_mps, max_power_kw, max_torque_nm, gear_ratio_factor=1.0):
    """
    Simplified engine envelope, NOT a measured G8MR dyno map.
    Power rises with speed, then is capped by max_power_kw.
    """
    rpm_proxy = max(900.0, speed_mps * 190.0 * gear_ratio_factor)
    torque = max_torque_nm * min(1.0, rpm_proxy / 3000.0)
    power_kw = torque * (rpm_proxy * 2.0 * np.pi / 60.0) / 1000.0
    return min(power_kw, max_power_kw)
