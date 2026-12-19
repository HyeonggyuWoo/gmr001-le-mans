def allocate_drive_power(required_wheel_kw, engine_available_kw, mgu_max_kw,
                         system_limit_kw, drivetrain_efficiency, soc,
                         soc_min=0.10, soc_max=0.90):
    """
    Positive traction demand: engine first, MGU assists up to its limit.
    Simplified strategy for research; not Genesis control software.
    """
    demand = max(0.0, required_wheel_kw / max(drivetrain_efficiency, 1e-6))
    engine_kw = min(engine_available_kw, demand, system_limit_kw)
    remaining = max(0.0, min(demand - engine_kw, system_limit_kw - engine_kw))
    mgu_kw = min(mgu_max_kw, remaining) if soc > soc_min else 0.0
    total_kw = engine_kw + mgu_kw
    return engine_kw, mgu_kw, min(total_kw, system_limit_kw)

def regenerative_braking(brake_force_n, speed_mps, mgu_max_kw, regen_efficiency,
                         drivetrain_efficiency, soc, soc_max=0.90):
    """Returns recovered battery power (kW) and regenerative wheel force (N)."""
    if speed_mps <= 0.5 or soc >= soc_max:
        return 0.0, 0.0
    requested_wheel_kw = max(0.0, brake_force_n * speed_mps) / 1000.0
    max_wheel_kw = mgu_max_kw / max(drivetrain_efficiency, 1e-6)
    regen_wheel_kw = min(requested_wheel_kw, max_wheel_kw)
    battery_charge_kw = regen_wheel_kw * drivetrain_efficiency * regen_efficiency
    regen_force = regen_wheel_kw * 1000.0 / speed_mps
    return battery_charge_kw, regen_force
