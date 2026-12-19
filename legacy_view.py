def render_legacy():
    import json
    from pathlib import Path
    import numpy as np
    import pandas as pd
    import streamlit as st
    import plotly.express as px
    import plotly.graph_objects as go
    from simulation.simulator import run_simulation

    st.title("GMR-001 Hybrid Powertrain & Energy Simulator")
    st.caption("공개 사양을 참고한 교육·연구용 종방향 시뮬레이션 — 실제 Genesis 제어 소프트웨어가 아닙니다.")

    spec_path = Path(__file__).parent / "data" / "vehicle_parameters.json"
    with open(spec_path, "r", encoding="utf-8") as f:
        public = json.load(f)

    with st.sidebar:
        st.header("차량 및 모델 설정")
        st.subheader("공개 사양")
        st.write(f"엔진: {public['engine_displacement_l']}L G8MR V8 트윈터보")
        st.write(f"엔진 성능 표기: {public['engine_power_hp_public']}hp")
        st.write(f"토크 표기: {public['engine_torque_nm_public']}Nm")
        st.write(f"MGU 한계: {public['mgu_max_power_kw']}kW")
        st.write(f"최소 중량: {public['minimum_mass_kg_public']}kg")
        st.write(f"최고속도 표기: {public['max_speed_kmh_public']}km/h")
        st.divider()
        st.subheader("차량 동역학")
        mass = st.number_input("시뮬레이션 질량 (kg)", 1030, 1300, 1112, 1,
                               help="공식 최소 중량 1030kg 또는 드라이버 포함 1112kg을 참고. 실제 주행 중량은 별도 확인 필요.")
        cd = st.slider("공기저항계수 Cd (가정)", 0.60, 1.20, 0.90, 0.01)
        area = st.slider("전면 면적 (m², 가정)", 1.4, 2.4, 1.8, 0.05)
        crr = st.slider("구름저항계수 Crr (가정)", 0.005, 0.030, 0.015, 0.001)
        grade = st.slider("도로 경사 (%)", -5.0, 5.0, 0.0, 0.1)
        air_density = st.slider("공기 밀도 (kg/m³)", 0.90, 1.40, 1.225, 0.005)
        st.divider()
        st.subheader("파워트레인 가정")
        engine_kw = st.slider("엔진 사용 가능 출력 (kW, 모델 입력)", 250, 520, 450, 5,
                              help="680hp 공개 표기를 그대로 실제 출력 맵으로 간주하지 않고, 연구용 엔진 출력 상한으로 설정.")
        engine_torque = st.slider("엔진 토크 기준값 (Nm)", 300, 700, 637, 5)
        system_limit = st.slider("시스템 출력 제한 (kW, 모델 가정)", 300, 520, 500, 5)
        mgu_kw = st.slider("MGU 최대 출력 (kW, 공식 사양)", 10, 50, 50, 1)
        battery_kwh = st.slider("배터리 용량 (kWh, 비공개 → 가정)", 0.5, 5.0, 1.5, 0.1)
        initial_soc = st.slider("초기 배터리 SOC (%)", 10, 90, 60, 1) / 100
        regen_eff = st.slider("회생제동 효율 (가정)", 0.30, 0.90, 0.70, 0.01)
        drivetrain_eff = st.slider("구동계 효율 (가정)", 0.80, 0.99, 0.94, 0.01)
        engine_eff = st.slider("엔진 열효율 (가정)", 0.20, 0.45, 0.34, 0.01)
        st.divider()
        st.subheader("주행 제어")
        dt = st.select_slider("시간 간격 (초)", options=[0.05, 0.1, 0.2, 0.5], value=0.1)
        duration = st.slider("시뮬레이션 시간 (초)", 60, 300, 120, 10)
        max_accel = st.slider("최대 가속도 (m/s²)", 1.0, 4.0, 2.5, 0.1)
        max_brake = st.slider("최대 감속도 (m/s²)", 1.0, 5.0, 3.0, 0.1)
        driver_kp = st.slider("속도 추종 민감도", 0.1, 2.0, 0.8, 0.1)

    st.subheader("주행 시나리오")
    scenario = st.selectbox("시나리오 선택", ["가속-순항-제동", "반복 가속 및 감속", "고속 순항 후 제동"])
    if scenario == "가속-순항-제동":
        phases = [(25, 180), (35, 180), (duration-60, 0)]
    elif scenario == "반복 가속 및 감속":
        phases = [(20, 140), (15, 70), (20, 180), (15, 80), (duration-70, 0)]
    else:
        phases = [(35, 250), (duration-35, 0)]

    phases = [(max(0.1, d), v) for d, v in phases if d > 0]
    phase_total = sum(d for d, _ in phases)
    if phase_total < duration:
        phases.append((duration-phase_total, phases[-1][1]))

    params = {
        "dt_s": dt, "duration_s": duration, "mass_kg": mass,
        "air_density": air_density, "cd": cd, "frontal_area_m2": area,
        "crr": crr, "grade_percent": grade,
        "drivetrain_efficiency": drivetrain_eff, "engine_efficiency": engine_eff,
        "regen_efficiency": regen_eff, "battery_capacity_kwh": battery_kwh,
        "mgu_max_kw": mgu_kw, "system_limit_kw": system_limit,
        "engine_max_kw": engine_kw, "engine_max_torque_nm": engine_torque,
        "fuel_lhv_mj_kg": 43.0, "fuel_density_kg_l": 0.745,
        "initial_soc": initial_soc, "max_accel_mps2": max_accel,
        "max_brake_mps2": max_brake, "driver_kp": driver_kp,
        "max_speed_kmh": public["max_speed_kmh_public"], "phases": phases
    }

    if st.button("시뮬레이션 실행", type="primary", use_container_width=True):
        df = run_simulation(params)
        st.session_state["sim_df"] = df
        st.session_state["sim_params"] = params

    if "sim_df" in st.session_state:
        df = st.session_state["sim_df"]
        st.subheader("시뮬레이션 결과")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("최고 속도", f"{df.speed_kmh.max():.1f} km/h")
        c2.metric("누적 연료 소비량", f"{df.fuel_used_l.iloc[-1]:.3f} L")
        c3.metric("최종 배터리 SOC", f"{df.battery_soc_pct.iloc[-1]:.1f}%")
        recovered_kwh = np.trapezoid(df.regen_power_kw, df.time_s) / 3600
        c4.metric("회생 에너지", f"{recovered_kwh:.3f} kWh")

        fig_speed = go.Figure()
        fig_speed.add_trace(go.Scatter(x=df.time_s, y=df.target_speed_kmh, name="목표 속도", line=dict(dash="dash")))
        fig_speed.add_trace(go.Scatter(x=df.time_s, y=df.speed_kmh, name="실제 속도"))
        fig_speed.update_layout(title="차량 속도 추종", xaxis_title="시간 (s)", yaxis_title="속도 (km/h)", hovermode="x unified")
        st.plotly_chart(fig_speed, use_container_width=True)

        power_df = df[["time_s", "engine_power_kw", "mgu_drive_power_kw", "regen_power_kw", "friction_brake_power_kw"]].melt(
            "time_s", var_name="항목", value_name="출력 (kW)"
        )
        fig_power = px.line(power_df, x="time_s", y="출력 (kW)", color="항목", title="엔진·MGU·제동 에너지 흐름")
        st.plotly_chart(fig_power, use_container_width=True)

        fig_soc = px.line(df, x="time_s", y="battery_soc_pct", title="배터리 충전 상태 (SOC)")
        fig_soc.update_yaxes(title="SOC (%)")
        st.plotly_chart(fig_soc, use_container_width=True)

        fig_fuel = px.line(df, x="time_s", y="fuel_used_l", title="누적 연료 소비량")
        fig_fuel.update_yaxes(title="연료 (L)")
        st.plotly_chart(fig_fuel, use_container_width=True)

        with st.expander("계산 데이터 보기 / CSV 저장"):
            st.dataframe(df, use_container_width=True)
            st.download_button("결과 CSV 다운로드", df.to_csv(index=False).encode("utf-8-sig"),
                               "gmr001_simulation.csv", "text/csv")
    else:
        st.info("왼쪽 설정과 주행 시나리오를 선택한 뒤 '시뮬레이션 실행'을 누르세요.")

    st.divider()
    st.caption("모델 한계: 실제 GMR-001의 엔진 맵, 기어비, 배터리 용량, MGU 제어 로직, 공력 맵, 타이어 데이터는 공개 입력값으로 확인되지 않아 일부 매개변수는 가정값입니다. 결과는 실차 성능 예측이나 공식 데이터가 아닌 교육·탐구용 추정치입니다.")
