# GMR-001 #19 르망 데이터 분석실

2026 르망 테스트 데이 #19 실제 사진을 사용합니다. 사진은 T GOUREAU의 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 저작물입니다. 자세한 출처는 [사진 크레딧](assets/PHOTO_CREDIT.md)을 참고하세요. 배포 방법은 [DEPLOY_KO.md](DEPLOY_KO.md)를 참고하세요.

2026 르망 24시간 레이스의 Genesis Magma Racing #19 공식 타이밍 기록을 활용한 비공식 교육용 Streamlit 대시보드입니다.

## 실행

Python 3.10 이상 권장. VS Code에서 이 폴더를 열고 기존 가상환경이 있으면 다음을 실행합니다.

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

새 폴더라면 먼저 `python3 -m venv .venv`를 실행하세요. Windows에서는 `.venv/Scripts/python.exe`를 사용합니다. 브라우저 주소는 보통 http://localhost:8501 입니다.

## 사용법

- 기본 화면에서 372개 랩 중 두 개를 선택합니다.
- 최대 지연, 최고 랩, 최고 측정속도 버튼으로 해당 랩을 바로 선택합니다.
- 랩타임, 섹터, 측정 지점 속도, 공개 최고속도 표기를 비교합니다.
- 이상치 순위는 전체 랩의 중앙값과 MAD를 사용한 느린 방향의 편차입니다. 피트 출입, 정차, 트래픽, 세이프티카 등 원인은 이 데이터만으로 구분할 수 없습니다.
- 상단의 기존 하이브리드 시뮬레이터에서 기존 가속·순항·제동·회생 계산을 실행할 수 있습니다. 이는 가정 기반 1차원 모델입니다.

## 데이터 출처

- [FIA 공식 최종 분류](https://www.fia.com/events/world-endurance-championship/season-2026/24-hours-le-mans/race-classification) — #19 P13, 372랩, 최고 랩 3:27.645 (Lap 297), 총 24:04:04.363.
- [FIA WEC Hour 24 Sector Analysis](https://fiawec.alkamelsystems.com/Results/15_2026/03_LE%20MANS/657_FIA%20WEC/202606131600_Race/24_Hour%2024/23_Analysis_Race_Hour%2024.PDF) — 랩타임, 누적 시간, 섹터, T. Spd, 드라이버 번호를 전사했습니다. 누적 시간 연속성과 섹터 합을 검사했습니다. 확인할 수 없는 섹터는 null입니다.
- [Genesis 공식 미디어룸](https://newsroom.genesis.com/surviving-le-mans-genesis-magma-racings-historic-24-hour-debut/) — #19 야간 사진. 사진 권리는 원권리자에게 있습니다. 재배포나 상업적 사용 전 이용 조건을 확인하세요.
- [Genesis 기술 사양표](https://motorsport.hyundai.com/Corporate%20Site/Car%20Spec/GMR-001/2026_Genesis_CarSpec_2026.pdf) — 차종 공개 사양입니다.
- [Circuit de la Sarthe 중심선](https://github.com/tobi/track-atlas/tree/main/tracks/circuit-de-la-sarthe) — © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). 포함된 GeoJSON의 원본은 해당 저장소의 raw/layers/24h.geojson입니다.

## 해석상 한계

측정 지점 속도는 랩 최고속도와 다를 수 있습니다. 공개 최고속도 345 km/h는 비교 기준이며 실제 경기 세팅 및 측정 조건과 다를 수 있습니다. 랩 평균속도는 13.626 km를 랩타임으로 나눈 값입니다. 연료, SOC, 회생량, 순간 출력, GPS 위치 및 팀 내부 설정은 공식 랩 기록에서 확인되지 않아 실제 데이터로 표시하지 않습니다. 지도는 서킷 중심선 도식입니다. 이 화면은 Genesis의 실제 내부 시스템을 재현한 것이 아닙니다.

## 파일

- app.py — 분석 화면
- analysis_19.py — 랩 통계와 데이터 로딩
- data/laps_19.json — 공식 타이밍 전사 데이터
- data/sarthe_24h.geojson — 서킷 중심선
- assets/ — 차량 사진
- legacy_view.py, simulation/ — 기존 시뮬레이터
- README_legacy.md — 기존 설명
