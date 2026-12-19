def update_soc(soc, battery_capacity_kwh, battery_power_kw, dt_s):
    """
    battery_power_kw > 0: discharge to support motor
    battery_power_kw < 0: charge from regenerative braking
    """
    if battery_capacity_kwh <= 0:
        return soc
    delta_kwh = battery_power_kw * dt_s / 3600.0
    new_soc = soc - delta_kwh / battery_capacity_kwh
    return max(0.05, min(0.95, new_soc))
