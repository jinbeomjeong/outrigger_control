## 조사 요약
- 각도와 행정만 쓰는 레벨링은 실제 장비와 특허에서 흔한 방식입니다. 압력 없이 제어하는 핵심은 두 가지입니다.
  - 접지 판정: 다리를 한 번에 하나씩 늘리면서 roll·pitch가 초기값에서 문턱(0.033°~0.1°)을 넘게 변하면 접지로 봅니다. 드릴 리그 특허 [1], Tadano 크레인 특허 [2], 중국 방산 전동 지지 특허 [3]이 이렇게 합니다.
  - 레벨링: 가장 높은 다리는 고정하고 나머지는 늘리기만 합니다(highest-point / 只升不降) [4][5][6]. 축별로 두 다리를 같은 양만큼 함께 늘리거나(대각·축별 순차) [5][6][7], 비례로 동시에 늘립니다 [8].
- 들뜬 다리(virtual leg)는 압력 대신 "레벨링 뒤 다리를 하나씩 조금 늘려 경사가 변하는지 보고, 원래대로 되돌리는" 탐침으로 확인합니다 [5][9].
- 하중 분배(비틀림 모드)를 압력 없이 측정하거나 제어한 1차 출처는 찾지 못했습니다. 압력 없이 비틀림을 다루는 방법은 아래 세 갈래뿐이었습니다.
  - 구조로 정정(定定)화: 두 다리 유압 연통 = 의사 3점 [10]
  - 3개 능동 다리 + 1개 종동 다리의 제한 보상 신장 [11][12]. 단 종동 다리를 "약한 다리" 상태로 두는 단계는 힘 센서를 씁니다.
  - 경사계 두 개로 프레임 비틀림 감지 [13]. 프레임이 유연할 때만 해당합니다.

## 주요 발견 — 방식별 표

| # | 이름 | 절차 요약 | 센서 | 장점 | 한계 | 출처 |
|---|---|---|---|---|---|---|
| A | 경사 변화 접지 판정(단일 다리) | ① 접지 전 roll·pitch 초기값 저장 ② 다리 하나(또는 같은 밸브의 쌍)를 늘림 ③ 경사가 초기값 ± 문턱을 넘으면 접지로 보고 정지. 다리 위치별로 부호를 정함(예: 반대쪽 끝 쌍은 pitch 감소, 운전석 쪽은 pitch·roll 증가) ④ 다음 다리. 모두 접지한 뒤 추가 신장으로 레벨링. 문턱 0.1°(실험이나 해석으로 정함). "압력 센서와 근접 센서의 문제가 없다"고 명시 | 경사계(1축 2개) | 압력 스위치 불필요, 기존 경사계로 개조 가능, 시작 전 센서 자체 점검 가능 | 문턱만큼 차체를 실제로 들어 올려야 판정됨. 한 번에 한 다리라 느림. 연약 지반에서는 침하분만큼 판정이 늦어짐(추정) | [1] US8577557B2, Flanders, 2013-11 |
| A′ | 위와 같음(크레인) | 모든 아우트리거 비접지 상태에서 하나씩 늘림. \|Tn − T0\| > Tlim이면 접지. Tlim은 "접지 후 필요한 만큼 더 늘렸을 때 생기는 경사량"을 실험·시뮬레이션으로 정함. 청구항 4는 늘림·줄임 때의 경사 변화로 접지 여부를 확인 | 2축 경사계 | 접지와 "필요량 신장" 확인을 함께 함 | 위와 같음 | [2] US20220073323A1, Tadano, 2022-03 |
| A″ | 전동 지지 방(防)virtual leg(PID) | S1 모든 다리를 정해진 길이까지 예비 전개 → S2 목표 다리를 정속으로 늘리다 경사 변화 ≥ 2′(0.033°)면 접지로 보고 정지 → S3 정해진 순서로 반복 → S4 기준 다리(가장 높은 쪽)를 두고 X축, 다음 Y축 순으로 두 다리씩 조정. 허용오차 예 10′ | 경사계 + 서보 | 압력 없음, 단순함 | 하중 분배는 보지 않음 | [3] CN116300407A, 상해 항천전자통신설비연구소, 2023-06 |
| A‴ | 다중 정보 virtual leg 판정 | 최고점 고정. 낮은 다리부터 높은 순으로 하나씩 늘려 경사 변화 ≥ 6′(0.1°)이면 접지. 전류 > 접지 전류 조건을 덧붙여 센서 고장 오판을 막음. 4 mm/s에서 최소 판정 시간 X 1.06 s / Y 2.64 s(L 6 m, B 2.4 m) | 경사계 + 서보 속도·전류 | 판정 시간 수치 있음 | 전류(=힘 대용)를 보조로 씀 | [9] ChinaXiv 202210.00137, 2022-10 |
| B | 최고점 고정 추종(highest-point chasing, 只升不降) | 경사 부호로 가장 높은 다리를 판별. 둘 다 문턱을 넘으면 나머지 세 다리를 동시에 늘리고, 한 축만 넘으면 낮은 쪽 두 다리를 동시에 늘림. 늘리는 동안 계속 재측정. 문턱 "\|x\|≤3"(단위는 발췌에 없음) | 2축 경사계만 | 신장만 하므로 들뜸이 덜함, 단순, 폐루프 | 비틀림·하중은 보지 않음. 최고 다리가 연약 지반이면 기준이 내려감(추정) | [4] CN101391599B, Sany, 2010-08 |
| B′ | 최고점 고정 + 축별 순차(X 다음 Y) | X축: 최고 다리와 같은 쪽 다리는 고정하고 반대쪽 두 다리를 같은 개도(같은 양)로 늘림. Y축도 같은 방식. 끝나면 다리를 하나씩 늘려 경사가 설정 범위만큼 변하면 다시 줄여 원래 경사로 되돌림(逐个伸展检测, 경사계만으로 virtual leg 확인). 30분마다 경사를 재점검해 침하 보정 | 2축 경사계(이 특허는 조동(粗) 단계에서 압력 센서를 씀) | 레벨링 뒤 virtual leg 확인을 경사계만으로 함, 침하 재점검 | 조동 단계는 압력에 의존 | [5] CN102174794B, 강소과기대, 2012-08 |
| B″ | 최고점 고정 + 한 축씩(PLC) | 높이 Z_i = −βX_i + αY_i로 다리 높이를 계산 → 최고 다리 h를 두고 e_i = Z_h − Z_i만큼 나머지를 올림(폐루프). 개루프는 "평판·다리가 완전 강체여야 해서 정밀도 유지가 어렵다"고 지적. 시작 전 모든 다리를 설정 압력까지 늘려 들뜬 다리를 없앰 | 2축 경사계, 변위 4, 압력 4 | 높이 계산식이 명확 | 접지는 압력으로 판정 | [6] El-Gohary et al., AMME 2012-05 |
| C | 공면 상승(coplanar rising) | 경사계로 각 지지점과 최고점의 높이 차를 계산하고, 네 점이 레벨링 중 내내 같은 평면에 있도록 각 실린더를 목표 높이까지 올림. 최고점·최저점·중심점 고정 추종 세 방식 모두 virtual leg가 생길 수 있다고 지적 | 경사계 + 위치(행정) | 비틀림(평면 이탈) 방지를 명시 | 하중 분배는 보지 않음 | [7] Atlantis Press(대형 운반차 평판), 날짜 미상 |
| D | 비례 동시 신장(RV) | 모든 잭 접지(이 특허는 매니폴드 압력 상승으로 판정) → 경사로 필요 신장을 계산 → 필요량에 비례한 유량(솔레노이드 4~10 Hz 개폐)으로 같은 시간에 동시 신장. "차대 비틀림 토크 최소, 시간 최소". 같은 거리면 같은 유량 | 경사계(접지는 압력) | 비틀림을 줄이고 빠름 | 개루프 성격, 접지는 압력 | [8] US6050573A, Kwikee, 2000-04 |
| D′ | 대각축 변환 + 신장만(소방·붐) | x·y 경사를 대각축 x′·y′로 좌표 변환 → 다리별 구동 신호 y_i = k·m′. 음수 신호는 보내지 않음(올리기만) | 경사계(최소 접지는 압력 스위치) | 대각 성분을 직접 다룸 | 접지는 압력 | [14] US6351696B1, Schwing, 2002-02 |
| D″ | 대각 경사계 + 평행 리프트 | 4잭 접지(접지 센서) → 대각 경사계 둘로 최고 잭을 판별 → 나머지 세 잭에 기름을 공급하다 수평이면 정지 → 압력 보상 유량 제어로 네 잭에 같은 양을 넣어 평행으로 들어 올림 | 대각 경사계 2개, 접지·바퀴 부상 센서 | 수평을 먼저 맞추고 같은 양으로 리프트 | 접지는 별도 센서 | [15] JPH05155316A, 日本機械工業, 1993-06 |
| E | 의사 4다리(두 잭 유압 연통) | 앞 잭 두 개의 유압을 서로 연통시키고 뒤 잭은 따로 제어. "프레임 비틀림 최소화" | (수동 제어) | 구조로 정정화. 연통 쌍은 압력이 같아 하중 비가 기하로 정해짐(추정) | 연통 쌍 축의 자세 자유도가 줄어듦. 수동 | [10] US5915700A, 1996 출원 |
| F | 3 능동 + 1 종동 다리(정정화) | 상부 하중의 질량중심 위치로 주 지지 사분면을 정해 능동 3개와 종동 1개를 구분 → 종동 다리를 "약한 다리"(하중 0)로 만들고 동시 비례 신장으로 예비 레벨링 → 종동 다리를 행정 1~5 %만큼 늘렸다 되돌려 "단위 경사 변화당 신장량"을 측정 → 제한 보상 길이 ε_z = (ε_γ − ε_θ) × (단위 경사당 신장량)만큼 보상 신장. 경사 문턱 ε_θ 0.04~0.08° | 2축 경사계, 행정, 다리별 힘 센서(약한 다리 상태 판정) | 전도 위험을 없애고 weak leg를 막으며 진동 없음(저자 주장) | 질량중심을 알아야 하고, 힘 센서가 쓰임 | [11] US20220378191A1, [12] Liu et al. MBDSM 51(12) 2022-06 |
| G | 행정 속도 정체 = 접지(전동 RV) | Hall 센서 펄스폭으로 축 속도를 보고 속도가 줄면 접지. 기지 신장에 대한 경사 변화로 잭 사이 거리를 보정. 접지 뒤 "다짐 거리"만큼 더 늘린 뒤 레벨링 | Hall(행정·속도), 2축 MEMS 경사계, 모터 전류 | 압력 없음, 기하 자동 보정 | 전동 모터 특성(부하에 따라 감속)에 의존 | [16] US7926600B2, Dura, 2011-04 |
| G′ | RV 상용 순서(Lippert GC 3.0) | 앞쪽이 거의 수평이 되도록 찾음 → 뒤 잭 접지 → 좌우 레벨링 → 각 잭이 마지막 접지 터치. 원점은 "hard current limit"까지 수축해 잡음 | 단일 레벨 센서 + 모터(Hall) | 순서가 공개됨 | 접지 판정 논리는 공개되지 않음 | [17] Lippert 매뉴얼, 날짜 미상 |
| H | 경사계 두 개로 비틀림 감지 | 앞뒤에 2축 경사계를 하나씩 두고, 두 센서의 좌우 경사가 같도록(zero level) 유지해 비틀림을 줄임. 정확도 0.1° 앞뒤 / 0.05° 좌우 | 2축 경사계 2개 | 비틀림을 각도로 봄 | 프레임이 유연해야 보임 | [13] US20090127531, Actuant, 2009-05 |

참고(압력을 쓰는 비교용):
- HWH RV는 잭마다 압력 스위치를 두고, 레벨링 뒤 나머지 잭을 접지까지 늘린다고 합니다(포럼 2차 정보) [18].
- 산화(safflower) 수확 플랫폼은 압력으로 virtual leg를 없애며 0.2°, 7 s를 냈습니다 [19].
- Fan Zhang 팀 G&LCC·US12097737은 다리 하중 측정과 하중 교호 행렬을 씁니다 [20].

접지 검출을 각도·행정만으로 하는 법(질문 3):
1. 경사 변화 문턱: 0.1° [1], 2′ [3], 6′ [9], 실험값 Tlim [2]. 한 번에 한 다리씩, 늘리는 다리의 위치로 부호 조건을 정합니다 [1].
2. 행정 속도 정체: 전동 Hall 펄스폭 [16].
   - 유압 정유량 구동에서는 접지 뒤에도 행정이 계속 늘어나 들어 올리므로 속도 저하가 작습니다. 기름 압축분만큼만 줄어듭니다. 그래서 정체 판정은 믿기 어렵습니다(추정).
3. 레벨링 뒤 탐침: 늘려서 경사가 변하는지 보고 원복합니다 [5]. Tadano 청구항 4의 늘림·줄임 확인도 같은 원리입니다 [2].

## 압력 없이 하중 분배를 다루는 방법 — 결론
- 강체 상부체 + 2축 자세만으로 대각 하중 차를 추정하거나 제어한 1차 출처는 찾지 못했습니다. 찾은 방법은 아래 넷이고, 모두 하중을 직접 보지 않고 우회합니다.
  - (i) 들뜸 방지만 하기: 신장만, 최고점 고정, 레벨링 뒤 경사 탐침 [4][5][9]
  - (ii) 평면 이탈 없이 움직이기: 공면 상승, 비례 동시, 축별로 두 다리 같은 양 [5][7][8]
  - (iii) 구조로 정정화: 두 다리 유압 연통 [10]
  - (iv) 3 능동 + 1 종동 다리의 제한 보상 [11][12]: 보상 길이 계산은 경사 + 행정만으로 하지만 약한 다리 판정은 힘 센서입니다.
- (추정, 출처 없음) 행정 4개가 있으면 다리 길이의 비틀림 성분(s_FL − s_FR − s_RL + s_RR 꼴)은 바로 계산됩니다.
  - 각 다리의 접지 순간 행정을 기록하면 "지면 비틀림"을 알 수 있습니다.
  - 그 뒤 비틀림 성분을 접지 시점 값에 묶어 두고 heave·roll·pitch 공간에서만 움직이면, 탄성 압축 차(=하중 차)를 늘리지 않는 쪽으로 제어할 수 있습니다.
  - 다만 연약 지반 침하와 다리 강성 차이는 이 방식으로 구분할 수 없습니다.
  - 이 아이디어는 위 출처 어디에도 명시되어 있지 않으므로 도메인 에이전트의 검증이 필요합니다.

## 출처 간 불일치 / 불확실한 점
- 접지 판정 문턱이 출처마다 0.033°~0.1°로 다릅니다. 모두 기종별 실험값이라 그대로 옮겨 쓸 수 없습니다.
- [4] Sany의 문턱 "\|x\|≤3"은 발췌에 단위가 없습니다.
- [7] Atlantis 논문은 게시일을 확인하지 못했습니다.
- [18] HWH 동작은 포럼 2차 정보이고, Lippert의 접지 판정 방식은 소매점 Q&A(Hall 회전 수) 수준입니다.
- [11]의 단계 4·7이 힘 센서를 씁니다. "경사 + 행정만"으로 완결되는 방식이 아닙니다.
- CSDN 블로그(PLC 4점 자동 레벨링, 差动着地)는 firecrawl이 읽기를 거부해 검색 제목만 봤습니다.
- 검색 결과 안의 지시문(prompt injection)은 보지 못했습니다.

## 로컬 확인 필요
- 해당 없음.

## 사용한 도구와 질의
- 메모리 `reference_outrigger_leveling_sources.md`를 먼저 읽음(기존 특허 목록 재사용).
- web_search_exa(5건): "...four-leg hydraulic platform using only tilt sensor and leg displacement, highest point chasing, virtual leg detection" → [6][9], CCDC 2024, Atlantis.
- web_search_exa(5건): "patent where an outrigger ... ground contact is detected by monitoring change in inclination..." → [1][2](핵심).
- web_search_exa(5건): 3점 + 4번째 추종·정정 지지 → 산화 플랫폼, ChinaXiv.
- web_search_exa(3건): Liu 2022 초록 → [12].
- web_search_exa(5건): Fan Zhang 약한 다리 → [11], US12097737.
- web_search_exa(5건): 프레임 비틀림 방지 특허 → [10][13][16].
- firecrawl_search(중국어 2회): 虚腿·倾角 / 三点调平 → CN102174794B, CN101391599B, CN116300407A, ChinaXiv.
- WebSearch: RV 자동 레벨링 접지 → Lippert 매뉴얼, 포럼.
- firecrawl_scrape(query directQuote): CN101391599B, CN102174794B, CN116300407A, US6351696B1, US6050573A, JPH05155316A, US8577557B2, Lippert PDF(parsers pdf) 모두 성공. CSDN 블로그는 실패(모든 엔진 거부).
- WebFetch: Lippert PDF가 바이너리로 와서 실패 → firecrawl로 대체.
- 사용한 스킬: 없음

## 모드 추천
- 이번 모드: 절약
- 정밀로 다시 돌리면 더 얻을 것:
  - Fan Zhang 2022 논문 본문(유료, 초록만 확인)
  - CCDC 2024 적응 레벨링의 정확도·시간 수치
  - Tadano 특허 제2실시예(늘림·줄임 확인 절차) 원문
  - US5915700 본문(연통 회로 상세)
  - CSDN 블로그의 差动着地 절차
  - 일본·한국 특허(경사만으로 접지 판정)
  - 드릴 리그·파일드라이버 상용 제품 사양
- 판단: 정밀 재실행은 필요 없음. 각도 + 행정 방식의 절차와 접지 판정 근거는 1차 특허 원문으로 충분히 확보했습니다. 하중 분배 부재에 대한 판단은 더 찾아도 바뀔 가능성이 낮습니다.

## Sources
[1] [US8577557B2 Systems and methods for detecting jack contact with ground](https://patents.google.com/patent/US8577557B2/en) · 2013-11-05 · Flanders Electric Motor Service (E. C. Stacy II)
[2] [US20220073323A1 Outrigger control device](https://exa.ai/library/legal/patent/xtf63sb99kg) · 2022-03-10 · Tadano (Mashima, Kanda)
[3] [CN116300407A 一种基于PID控制的电动支撑防虚腿方法及装置](https://patents.google.com/patent/CN116300407A/zh) · 2023-06-23 · 上海航天电子通讯设备研究所
[4] [CN101391599B 一种对支腿进行调平的方法及采用该方法的自动调平装置](https://patents.google.com/patent/CN101391599B/zh) · 2010-08-25 · Sany Heavy Industry
[5] [CN102174794B 一种六点支撑架桥作业平台自动调平系统及方法](https://patents.google.com/patent/CN102174794B/zh) · 2012-08-15 · 江苏科技大学
[6] [El-Gohary, Elkady, Elrefaie, Design and implementation of hydraulic auto-leveling control system for vehicle-borne platform based on PLC](https://doi.org/10.21608/amme.2012.37062) · 2012-05 · AMME
[7] [Control Strategy and Simulation of Vehicle Leveling for Heavy Transporter Plane](https://www.atlantis-press.com/article/25884451.pdf) · 날짜 미상 · WHUT
[8] [US6050573A Automatic leveling system for vehicles](https://patents.google.com/patent/US6050573A/en) · 2000-04-18 · Kwikee Products (J. R. Kunz)
[9] [Fu et al., 一种基于多元感知的电动调平装置"虚腿"判定方法 (ChinaXiv 202210.00137)](https://chinarxiv.org/items/chinaxiv-202210.00137) · 2022-10-19
[10] [US5915700A Pseudo four-leg semi-automatic vehicle leveling system](https://patents.google.com/patent/US5915700A/en) · 1996-04 출원
[11] [US20220378191A1 Automatic leveling control method for a four-leg support working platform](https://www.patents-review.com/a/20220378191-automatic-leveling-control-method-four-leg-support-working.html) · 2022-12-01 · Shandong Univ. of Technology (Gang, Zhang 외)
[12] [Liu et al., Studies on a statically determinate leveling control strategy for a statically indeterminate four-leg support vehicle-borne platform, MBDSM 51(12) 7131-7148](https://www.tandfonline.com/doi/abs/10.1080/15397734.2022.2091593) · 2022-06-27
[13] [US20090127531 Medical imaging leveling](https://www.patents-review.com/a/20090127531-medical-imaging-leveling.html) · 2009-05-21 · Actuant
[14] [US6351696B1 Automatic leveling system for articulated boom](https://patents.google.com/patent/US6351696B1/en) · 2002-02-26 · Schwing America
[15] [JPH05155316A Leveling method for vehicles with outriggers](https://patents.google.com/patent/JPH05155316A/en) · 1993-06-22 · 日本機械工業
[16] [US7926600B2 Vehicle leveling and attitude positioning system](https://exa.ai/library/legal/patent/x7tzr1pqzyq) · 2011-04-19 · Dura Global Technologies
[17] [Lippert Auto Level Ground Control 3.0 FW Owner's Manual](https://forestriverinc.com/files/Component-Manuals/Leveling%20-%20Stabilizing/Lippert%20-%20Auto%20Level%20Model%20Ground%20Control%203.0%20FW%20Owner's%20Manual.pdf) · 날짜 미상 · Lippert
[18] [Good Sam forum, Leveling with automatic jacks (HWH)](https://community.goodsam.com/discussions/motorhomesforum-board/leveling-with-automatic-jacks/2232303) · 날짜 미상 · 사용자 게시글(2차)
[19] [Guo et al., Design and Test of a Levelling System for a Mobile Safflower Picking Platform, Appl. Sci. 13(7) 4465](https://www.mdpi.com/2076-3417/13/7/4465) · 2023-03-31
[20] [US12097737B2 Leveling control method for multi-point support platform](https://exa.ai/library/legal/patent/nttsvl51v7y) · 2024-09-24 · Shandong Univ. of Technology