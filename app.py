from pathlib import Path
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analysis_19 import (load_laps, load_track, format_lap,
                         TRACK_LENGTH_KM, PUBLIC_MAX_KMH)
from legacy_view import render_legacy

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="GMR-001 | Le Mans #19", page_icon="🏁", layout="wide")
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background: #111216;}
.block-container {padding-top: 2rem; max-width: 1450px;}
.gmr-kicker {color:#ff7040; font-size:0.8rem; letter-spacing:0.18em; font-weight:700;}
.gmr-title {font-size:2.6rem; font-weight:750; line-height:1.2; margin-bottom:0.4rem;}
.gmr-sub {color:#aeb1ba; margin-bottom:1.2rem;}
[data-testid="stMetric"] {background:#202229; border:1px solid #353740; border-radius:10px; padding:14px;}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="gmr-kicker">GENESIS MAGMA RACING · RACE DATA LAB</div>', unsafe_allow_html=True)
st.markdown('<div class="gmr-title">GMR-001 / #19</div>', unsafe_allow_html=True)
st.markdown('<div class="gmr-sub">2026 LE MANS · CIRCUIT DE LA SARTHE · 교육용 분석 화면</div>', unsafe_allow_html=True)

page = st.radio("화면", ["르망 19번 분석", "기존 하이브리드 시뮬레이터"], horizontal=True)
if page == "기존 하이브리드 시뮬레이터":
    render_legacy()
    st.stop()

df = load_laps()
median = df.lap_s.median()
fast = df.loc[df.lap_s.idxmin()]
slow = df.loc[df.slow_score.idxmax()]

photo, info = st.columns([1.65, 1])
with photo:
    st.image(str(ROOT / "assets" / "gmr19_lemans_cc_by_sa.jpg"), use_container_width=True)
    st.caption("2026 르망 테스트 데이 #19 · 사진 T GOUREAU / "
               "[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:24_Heures_du_Mans_2026_Hypercar_No._19_Genesis_GMR-001-Hypercar.jpg) · "
               "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 원본 사진")
    st.link_button("Genesis 공식 #19 사진 보기", "https://newsroom.genesis.com/surviving-le-mans-genesis-magma-racings-historic-24-hour-debut/")
with info:
    st.markdown("### Race overview")
    st.markdown("**Genesis Magma Racing · GMR-001 Hypercar**")
    st.write("Jaminet / Chatin / Juncadella")
    a, b = st.columns(2)
    a.metric("종합 순위", "P13")
    b.metric("완주 랩", "372")
    a, b = st.columns(2)
    a.metric("최고 랩", format_lap(fast.lap_s), f"Lap {int(fast.lap)}")
    b.metric("레이스 시간", "24:04:04")
    st.caption("3.2 L V8 트윈터보 · MGU 최대 50 kW · 7단 · 공개 최고속도 표기 345 km/h")
    st.caption("공식 사양은 차종 기준이며 #19의 당일 세팅·BoP 값은 비공개입니다.")

st.divider()
st.markdown("## 랩 선택 및 비교")
st.caption("공식 랩타임·섹터·측정 지점 속도를 사용합니다. 기본 선택은 중앙값 대비 가장 느린 랩입니다.")
peak = df.loc[df.trap_kmh.idxmax()]
if "selected_lap" not in st.session_state:
    st.session_state.selected_lap = int(slow.lap)
if "reference_lap" not in st.session_state:
    st.session_state.reference_lap = int(fast.lap)

def choose_lap(lap):
    st.session_state.selected_lap = int(lap)

p1, p2, p3 = st.columns(3)
p1.button(f"최대 지연 · L{int(slow.lap)}", on_click=choose_lap, args=(slow.lap,))
p2.button(f"최고 랩 · L{int(fast.lap)}", on_click=choose_lap, args=(fast.lap,))
p3.button(f"최고 측정속도 · L{int(peak.lap)}", on_click=choose_lap, args=(peak.lap,))
left, right = st.columns(2)
with left:
    selected = st.selectbox("분석할 랩", df.lap.tolist(), key="selected_lap",
                            format_func=lambda n: f"Lap {n}")
with right:
    reference = st.selectbox("비교할 랩", df.lap.tolist(), key="reference_lap",
                             format_func=lambda n: f"Lap {n}")
r = df.loc[df.lap == selected].iloc[0]
q = df.loc[df.lap == reference].iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("선택 랩타임", format_lap(r.lap_s), f"{r.lap_s-q.lap_s:+.3f} s")
c2.metric("랩 평균속도¹", f"{r.average_kmh:.1f} km/h")
c3.metric("측정 지점 속도", "—" if pd.isna(r.trap_kmh) else f"{r.trap_kmh:.1f} km/h")
c4.metric("중앙값 대비", f"{r.delta_median_s:+.3f} s")
st.caption(f"선택 랩 드라이버 · {r.driver} / 비교 랩 드라이버 · {q.driver}  ·  ¹ 13.626 km ÷ 랩타임으로 계산")
if not pd.isna(r.trap_kmh):
    st.write(f"공개 최고속도 표기 345 km/h 대비 측정 지점 차이 **{r.trap_vs_spec_kmh:+.1f} km/h**")
st.caption("측정 지점 속도와 제조사 최고속도 표기는 측정 조건이 다릅니다. 차이만으로 고장이나 규정 위반을 판정할 수 없습니다.")

sector_fig = go.Figure()
for row, label, color in [(r, f"Lap {selected}", "#ff7040"), (q, f"Lap {reference}", "#56a8e6")]:
    sector_fig.add_bar(name=label, x=["Sector 1", "Sector 2", "Sector 3"],
                       y=[row[f"sector{i}_s"] for i in (1, 2, 3)], marker_color=color)
sector_fig.update_layout(title="섹터 시간 비교", barmode="group", yaxis_title="초",
                         template="plotly_dark", paper_bgcolor="#111216", plot_bgcolor="#111216")
st.plotly_chart(sector_fig, use_container_width=True)
if any(pd.isna(row[f"sector{i}_s"]) for row in (r, q) for i in (1, 2, 3)):
    st.info("공식 분석표에서 확인되지 않은 섹터는 그래프에서 비워 둡니다.")

st.markdown("## 랩별 기록")
log_scale = st.checkbox("랩타임 로그 축 사용", value=True)
fig = go.Figure(go.Scatter(x=df.lap, y=df.lap_s, mode="markers",
                           marker=dict(color=df.slow_score, colorscale="Turbo", size=7,
                                       colorbar=dict(title="느린 정도")),
                           text=df.driver, hovertemplate="Lap %{x}<br>%{y:.3f} s<br>%{text}<extra></extra>"))
fig.add_hline(y=median, line_dash="dash", annotation_text="중앙값")
fig.add_vline(x=selected, line_color="#ff7040")
fig.update_layout(template="plotly_dark", paper_bgcolor="#111216",
                  plot_bgcolor="#111216", xaxis_title="Lap", yaxis_title="랩타임 (s)",
                  yaxis_type="log" if log_scale else "linear")
st.plotly_chart(fig, use_container_width=True)

st.markdown("## 측정 속도와 공개 사양")
speed_fig = go.Figure(go.Scatter(x=df.lap, y=df.trap_kmh, mode="markers",
                                  marker=dict(color="#56a8e6", size=6), name="측정 지점 속도"))
speed_fig.add_hline(y=PUBLIC_MAX_KMH, line_dash="dash", line_color="#ff7040",
                    annotation_text="공개 최고속도 345")
speed_fig.add_vline(x=selected, line_color="#ff7040")
speed_fig.update_layout(template="plotly_dark", paper_bgcolor="#111216", plot_bgcolor="#111216",
                        xaxis_title="Lap", yaxis_title="km/h")
st.plotly_chart(speed_fig, use_container_width=True)
st.caption(f"최고 측정 지점 속도 {peak.trap_kmh:.1f} km/h · Lap {int(peak.lap)} · 공개 표기 대비 {peak.trap_vs_spec_kmh:+.1f} km/h")

with st.expander("이상치 순위 및 기준"):
    st.write("느린 정도 = (랩타임 − 전체 중앙값) ÷ (1.4826 × MAD). 전체 랩을 포함합니다.")
    st.write("피트 출입, 정차, 트래픽, 세이프티카 등은 시간이 길어지는 원인이 될 수 있습니다. 이 표만으로 원인을 확정할 수 없습니다.")
    st.dataframe(df.nlargest(15, "slow_score")[["lap", "lap_s", "delta_median_s", "slow_score", "trap_kmh", "driver"]],
                 use_container_width=True, hide_index=True)

st.markdown("## Circuit de la Sarthe")
track = load_track()
outline = next(f["geometry"]["coordinates"] for f in track["features"] if f["properties"].get("role") == "outline")
track_fig = go.Figure(go.Scatter(x=[p[0] for p in outline], y=[p[1] for p in outline],
                                 mode="lines", line=dict(color="#ff7040", width=5),
                                 name="24h centerline", hoverinfo="skip"))
corners = [f for f in track["features"] if f["properties"].get("role") == "corner"]
track_fig.add_scatter(x=[f["geometry"]["coordinates"][0] for f in corners],
                      y=[f["geometry"]["coordinates"][1] for f in corners],
                      mode="markers", marker=dict(color="#e0e4ee", size=7),
                      text=[f["properties"].get("display", "") for f in corners],
                      hovertemplate="%{text}<extra></extra>", name="Corners")
track_fig.update_layout(template="plotly_dark", paper_bgcolor="#111216", plot_bgcolor="#111216",
                        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x",
                        scaleratio=1 / math.cos(math.radians(47.95))), height=490,
                        margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(track_fig, use_container_width=True)
st.caption("24h 서킷 중심선 도식 · © OpenStreetMap contributors, ODbL · 랩별 차량 위치 GPS는 제공되지 않습니다.")

with st.expander("전체 기록 및 CSV"):
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("19번 랩 데이터 CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       "le_mans_2026_genesis_19.csv", "text/csv")
with st.expander("자료 출처와 모델의 한계"):
    st.markdown("""
- [FIA 공식 결과](https://www.fia.com/events/world-endurance-championship/season-2026/24-hours-le-mans/race-classification)
- [FIA WEC 24시간 섹터 분석표](https://fiawec.alkamelsystems.com/Results/15_2026/03_LE%20MANS/657_FIA%20WEC/202606131600_Race/24_Hour%2024/23_Analysis_Race_Hour%2024.PDF)
- [Genesis 공식 르망 사진 및 기사](https://newsroom.genesis.com/surviving-le-mans-genesis-magma-racings-historic-24-hour-debut/)
- [Genesis 기술 사양표](https://motorsport.hyundai.com/Corporate%20Site/Car%20Spec/GMR-001/2026_Genesis_CarSpec_2026.pdf)
- [서킷 중심선 자료](https://github.com/tobi/track-atlas/tree/main/tracks/circuit-de-la-sarthe) · [ODbL](https://opendatacommons.org/licenses/odbl/1-0/)
""")
    st.write("랩타임·섹터·측정 지점 속도는 공식 기록에서 옮겼습니다. 연료량, SOC, 순간 출력, 회생 에너지는 공개 랩 기록으로 확인할 수 없어 실제값으로 표시하지 않습니다. 기존 시뮬레이터 탭의 에너지 값은 가정 기반 계산입니다. 사진 권리는 원권리자에게 있습니다.")
