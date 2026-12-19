import numpy as np
import pandas as pd
from .vehicle import road_load, engine_power_curve
from .battery import update_soc
from .powertrain import allocate_drive_power, regenerative_braking

def build_speed_target(t, phases):
    """Piecewise target-speed profile. Each phase: duration_s, target_kmh."""
    elapsed = 0.0
    for duration, target in phases:
        if t < elapsed + duration:
            return target / 3.6
        elapsed += duration
    return phases[-1][1] / 3.6

def run_simulation(p):
    dt = p["dt_s"]
    duration = p["duration_s"]
    times = np.arange(0, duration + dt, dt)
    n = len(times)

    mass = p["mass_kg"]
    rho = p["air_density"]
    cd = p["cd"]
    area = p["frontal_area_m2"]
    crr = p["crr"]
    grade = p["grade_percent"]
    drivetrain_eff = p["drivetrain_efficiency"]
    engine_eff = p["engine_efficiency"]
    regen_eff = p["regen_efficiency"]
    battery_capacity = p["battery_capacity_kwh"]
    mgu_max = p["mgu_max_kw"]
    system_limit = p["system_limit_kw"]
    max_engine_kw = p["engine_max_kw"]
    max_torque = p["engine_max_torque_nm"]
    fuel_lhv = p["fuel_lhv_mj_kg"]
    fuel_density = p["fuel_density_kg_l"]
    initial_soc = p["initial_soc"]

    speed = np.zeros(n)
    accel = np.zeros(n)
    soc = np.zeros(n)
    soc[0] = initial_soc
    engine_kw = np.zeros(n)
    motor_kw = np.zeros(n)
    regen_kw = np.zeros(n)
    fuel_l = np.zeros(n)
    required_kw = np.zeros(n)
    aero_n = np.zeros(n)
    rolling_n = np.zeros(n)
    grade_n = np.zeros(n)
    brake_kw = np.zeros(n)
    target = np.array([build_speed_target(t, p["phases"]) for t in times])

    # A basic closed-loop driver follows the requested speed trace.
    kp = p["driver_kp"]
    max_accel = p["max_accel_mps2"]
    max_brake = p["max_brake_mps2"]

    for i in range(1, n):
        error = target[i] - speed[i-1]
        desired_accel = np.clip(kp * error, -max_brake, max_accel)

        aero, rolling, grade_force = road_load(
            speed[i-1], mass, rho, cd, area, crr, grade
        )
        aero_n[i] = aero
        rolling_n[i] = rolling
        grade_n[i] = grade_force

        # Positive force is traction; negative force is braking.
        inertial_force = mass * desired_accel
        road_force = aero + rolling + grade_force
        net_wheel_force = inertial_force + road_force

        if net_wheel_force >= 0:
            wheel_power_kw = net_wheel_force * max(speed[i-1], 0.5) / 1000.0
            engine_available = engine_power_curve(
                speed[i-1], max_engine_kw, max_torque
            )
            e_kw, m_kw, total_kw = allocate_drive_power(
                wheel_power_kw, engine_available, mgu_max, system_limit,
                drivetrain_eff, soc[i-1]
            )
            engine_kw[i] = e_kw
            motor_kw[i] = m_kw
            available_wheel_force = total_kw * 1000.0 * drivetrain_eff / max(speed[i-1], 2.0)
            actual_force = min(net_wheel_force, available_wheel_force)
            accel[i] = (actual_force - road_force) / mass
            required_kw[i] = wheel_power_kw
            # Fuel estimate: constant brake thermal efficiency assumption.
            engine_energy_kwh = e_kw * dt / 3600.0
            fuel_energy_mj = (engine_energy_kwh * 3.6) / max(engine_eff, 0.05)
            fuel_l[i] = fuel_energy_mj / max(fuel_lhv * fuel_density, 1e-6)
            battery_power = m_kw / max(drivetrain_eff, 1e-6)
            soc[i] = update_soc(soc[i-1], battery_capacity, battery_power, dt)
        else:
            requested_brake_force = abs(net_wheel_force)
            charge_kw, regen_force = regenerative_braking(
                requested_brake_force, speed[i-1], mgu_max, regen_eff,
                drivetrain_eff, soc[i-1]
            )
            friction_force = max(0.0, requested_brake_force - regen_force)
            actual_decel_force = regen_force + friction_force
            actual_force = -actual_decel_force
            accel[i] = (actual_force - road_force) / mass
            regen_kw[i] = charge_kw
            brake_kw[i] = friction_force * max(speed[i-1], 0.0) / 1000.0
            soc[i] = update_soc(soc[i-1], battery_capacity, -charge_kw, dt)

        speed[i] = max(0.0, min(speed[i-1] + accel[i] * dt, p["max_speed_kmh"] / 3.6))

    # Fill initial/derived channels and cumulative fuel.
    soc[0] = initial_soc
    cumulative_fuel = np.cumsum(fuel_l)
    df = pd.DataFrame({
        "time_s": times,
        "target_speed_kmh": target * 3.6,
        "speed_kmh": speed * 3.6,
        "acceleration_mps2": accel,
        "engine_power_kw": engine_kw,
        "mgu_drive_power_kw": motor_kw,
        "regen_power_kw": regen_kw,
        "friction_brake_power_kw": brake_kw,
        "required_wheel_power_kw": required_kw,
        "battery_soc_pct": soc * 100.0,
        "fuel_used_l": cumulative_fuel,
        "aero_drag_n": aero_n,
        "rolling_resistance_n": rolling_n,
        "grade_resistance_n": grade_n
    })
    return df
