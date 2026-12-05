# 지지 다각형·정적 전복 점검 (`dyn_checks.py support`)

판정: **일치** (`match`)

- 지지점 순서(반시계, +z에서 봄): FL → RL → RR → FR
- 지지면 z_s = z_ground − lift = -1.0509 − 0.05 = -1.1009 m (기체 좌표), h 기준 `frame`
- 중력 g = 9.80665 m/s², 방향 −z(세계)
- 다각형 면적 12.2661 m², 꼭짓점 평균 (-0.1311, -0.0188) m, 면적 중심 (-0.0933, -0.0185) m

## 지지 다각형 변·대각

| 변 | 방향 | 길이 [m] |
|---|---|---|
| FL-RL | left | 4.8523 |
| RL-RR | rear | 2.4108 |
| RR-FR | right | 4.8505 |
| FR-FL | front | 2.6476 |

| 대각 | 길이 [m] |
|---|---|
| FL-RR | 5.4871 |
| RL-FR | 5.4524 |

## 정적 전복각 [°] = atan(d/h)

| 사례 | 질량 [kg] | 무게중심 (x, y, z) [m] | h [m] | left (FL-RL) | rear (RL-RR) | right (RR-FR) | front (FR-FL) | 최소 |
|---|---|---|---|---|---|---|---|---|
| top | 38400.8 | (0.4602, -0.0014, 2.1835) | 3.2844 | 21.07 | 42.56 | 21.47 | 29.17 | 21.07 (FL-RL) |
| middle | 38400.8 | (0.4602, -0.0014, 1.4830) | 2.5839 | 26.09 | 49.41 | 26.56 | 35.36 | 26.09 (FL-RL) |
| bottom | 38400.8 | (0.4602, -0.0014, 0.7826) | 1.8835 | 33.90 | 58.02 | 34.44 | 44.23 | 33.90 (FL-RL) |

## 변별 수평 거리 d [m] (+ = 다각형 안)

| 사례 | left (FL-RL) | rear (RL-RR) | right (RR-FR) | front (FR-FL) | 꼭짓점 평균 대비 오프셋 (dx, dy) [m] |
|---|---|---|---|---|---|
| top | 1.2656 | 3.0162 | 1.2917 | 1.8336 | (0.5913, 0.0174) |
| middle | 1.2656 | 3.0162 | 1.2917 | 1.8336 | (0.5913, 0.0174) |
| bottom | 1.2656 | 3.0162 | 1.2917 | 1.8336 | (0.5913, 0.0174) |

## 경사 자세의 무게중심 투영 여유 [m] (+ = 안)

| 사례 | roll [°] | pitch [°] | 투영 (x, y) [m] | left (FL-RL) | rear (RL-RR) | right (RR-FR) | front (FR-FL) | 최소 |
|---|---|---|---|---|---|---|---|---|
| top | 0 | 3 | (0.6323, -0.0014) | 1.2711 | 3.1883 | 1.2945 | 1.6615 | 1.2711 (FL-RL) |
| top | 0 | -3 | (0.2881, -0.0014) | 1.2600 | 2.8441 | 1.2888 | 2.0057 | 1.2600 (FL-RL) |
| top | 4 | 0 | (0.4602, -0.2310) | 1.4951 | 3.0162 | 1.0620 | 1.8336 | 1.0620 (RR-FR) |
| top | -4 | 0 | (0.4602, 0.2283) | 1.0360 | 3.0162 | 1.5213 | 1.8336 | 1.0360 (FL-RL) |
| middle | 0 | 3 | (0.5956, -0.0014) | 1.2699 | 3.1516 | 1.2939 | 1.6982 | 1.2699 (FL-RL) |
| middle | 0 | -3 | (0.3248, -0.0014) | 1.2612 | 2.8808 | 1.2894 | 1.9690 | 1.2612 (FL-RL) |
| middle | 4 | 0 | (0.4602, -0.1820) | 1.4462 | 3.0162 | 1.1110 | 1.8336 | 1.1110 (RR-FR) |
| middle | -4 | 0 | (0.4602, 0.1793) | 1.0850 | 3.0162 | 1.4723 | 1.8336 | 1.0850 (FL-RL) |
| bottom | 0 | 3 | (0.5589, -0.0014) | 1.2687 | 3.1149 | 1.2933 | 1.7349 | 1.2687 (FL-RL) |
| bottom | 0 | -3 | (0.3615, -0.0014) | 1.2624 | 2.9175 | 1.2900 | 1.9323 | 1.2624 (FL-RL) |
| bottom | 4 | 0 | (0.4602, -0.1331) | 1.3972 | 3.0162 | 1.1600 | 1.8336 | 1.1600 (RR-FR) |
| bottom | -4 | 0 | (0.4602, 0.1303) | 1.1339 | 3.0162 | 1.4234 | 1.8336 | 1.1339 (FL-RL) |

## 정적 다리 하중 [kN] (강체 평판·수직 스프링)

강성 [N/m]: FL 1, FR 1, RL 1, RR 1 (같은 강성: 분배는 강성 비에만 의존하므로 값 자체는 결과에 무관)

| 사례 | 자세 | FL | FR | RL | RR | 합 | 기준 대비 max 상대차 |
|---|---|---|---|---|---|---|---|
| top | 수평 | 118.10 | 116.11 | 72.10 | 70.28 | 376.58 | 2.69e-07 |
| top | roll 0°, pitch 3° | 124.51 | 122.72 | 65.23 | 63.61 | 376.07 | - |
| top | roll 0°, pitch -3° | 111.37 | 109.17 | 78.77 | 76.76 | 376.07 | - |
| top | roll 4°, pitch 0° | 100.00 | 133.64 | 55.70 | 86.33 | 375.67 | - |
| top | roll -4°, pitch 0° | 135.63 | 98.01 | 88.14 | 53.89 | 375.67 | - |
| middle | 수평 | 118.10 | 116.11 | 72.10 | 70.28 | 376.58 | 2.69e-07 |
| middle | roll 0°, pitch 3° | 123.11 | 121.28 | 66.67 | 65.01 | 376.07 | - |
| middle | roll 0°, pitch -3° | 112.77 | 110.62 | 77.32 | 75.36 | 376.07 | - |
| middle | roll 4°, pitch 0° | 103.80 | 129.84 | 59.16 | 82.87 | 375.67 | - |
| middle | roll -4°, pitch 0° | 131.83 | 101.81 | 84.68 | 57.35 | 375.67 | - |
| bottom | 수평 | 118.10 | 116.11 | 72.10 | 70.28 | 376.58 | 2.69e-07 |
| bottom | roll 0°, pitch 3° | 121.71 | 119.83 | 68.12 | 66.41 | 376.07 | - |
| bottom | roll 0°, pitch -3° | 114.17 | 112.06 | 75.88 | 73.96 | 376.07 | - |
| bottom | roll 4°, pitch 0° | 107.59 | 126.04 | 62.62 | 79.41 | 375.67 | - |
| bottom | roll -4°, pitch 0° | 128.03 | 105.61 | 81.22 | 60.81 | 375.67 | - |

## 출처

- 도구: `C:\Users\jinbeom\.claude\tools\dynamics\dyn_checks.py` sha256 `478a6d2c541e0fc5b6a2896af651ae772707ad395340150c91eb1821d0271fd7`
- 입력 yaml: `C:\workspace\outrigger_control\02_params\rexome33.yaml` sha256 `ef2880f98aa6a20df18edd515fd227e886aa5c384f4ef235bc85d4cec38987ce`
- 입력 keymap: `C:\Users\jinbeom\.claude\tools\dynamics\examples\rexome33_support_keymap.json` sha256 `feffa18b93ba7bc5f27eb18e55adbc951c6c68a8bafe5e0fb5bda919eae933f7`
- 실행 인자: `support --from-yaml C:\workspace\outrigger_control\02_params\rexome33.yaml --keymap C:\Users\jinbeom\.claude\tools\dynamics\examples\rexome33_support_keymap.json --stiffness 1 --tilt-deg=0,3 --tilt-deg=0,-3 --tilt-deg=4,0 --tilt-deg=-4,0 --ref-tol 4.3e-7,1e-6 --out C:\workspace\outrigger_control\00_docs\00_cad\evidence\20261205_support\rexome33_support.json --md C:\workspace\outrigger_control\00_docs\00_cad\evidence\20261205_support\rexome33_support.md`

| 항목 | YAML 키 / 상수 | 값 | 출처 |
|---|---|---|---|
| points.FL.xy | `legs.FL.cylinder_axis_xy_m` | [2.2938, 1.3238] | YAML |
| points.FR.xy | `legs.FR.cylinder_axis_xy_m` | [2.2938, -1.3238] | YAML |
| points.RL.xy | `legs.RL.cylinder_axis_xy_m` | [-2.556, 1.1679] | YAML |
| points.RR.xy | `legs.RR.cylinder_axis_xy_m` | [-2.556, -1.2429] | YAML |
| z_ground | `ground.crawler_bottom_z_m` | -1.0509 | YAML |
| lift | `simulation.crawler_clearance_m` | 0.05 | YAML |
| gravity | `meta.gravity_m_s2` | 9.80665 | YAML |
| cases.top.mass | `superstructure.auger_levels.top.mass_kg` | 38400.8366 | YAML |
| cases.top.com | `superstructure.auger_levels.top.com_m` | [0.460190503, -0.00136232581, 2.18347069] | YAML |
| cases.top.reference_loads.FL | `superstructure.auger_levels.top.static_leg_loads_N.FL` | 118099.1 | YAML |
| cases.top.reference_loads.FR | `superstructure.auger_levels.top.static_leg_loads_N.FR` | 116106.0 | YAML |
| cases.top.reference_loads.RL | `superstructure.auger_levels.top.static_leg_loads_N.RL` | 72096.68 | YAML |
| cases.top.reference_loads.RR | `superstructure.auger_levels.top.static_leg_loads_N.RR` | 70281.81 | YAML |
| cases.middle.mass | `superstructure.auger_levels.middle.mass_kg` | 38400.8366 | YAML |
| cases.middle.com | `superstructure.auger_levels.middle.com_m` | [0.460190503, -0.00136232581, 1.48302254] | YAML |
| cases.middle.reference_loads.FL | `superstructure.auger_levels.middle.static_leg_loads_N.FL` | 118099.1 | YAML |
| cases.middle.reference_loads.FR | `superstructure.auger_levels.middle.static_leg_loads_N.FR` | 116106.0 | YAML |
| cases.middle.reference_loads.RL | `superstructure.auger_levels.middle.static_leg_loads_N.RL` | 72096.68 | YAML |
| cases.middle.reference_loads.RR | `superstructure.auger_levels.middle.static_leg_loads_N.RR` | 70281.81 | YAML |
| cases.bottom.mass | `superstructure.auger_levels.bottom.mass_kg` | 38400.8366 | YAML |
| cases.bottom.com | `superstructure.auger_levels.bottom.com_m` | [0.460190503, -0.00136232581, 0.782572771] | YAML |
| cases.bottom.reference_loads.FL | `superstructure.auger_levels.bottom.static_leg_loads_N.FL` | 118099.1 | YAML |
| cases.bottom.reference_loads.FR | `superstructure.auger_levels.bottom.static_leg_loads_N.FR` | 116106.0 | YAML |
| cases.bottom.reference_loads.RL | `superstructure.auger_levels.bottom.static_leg_loads_N.RL` | 72096.68 | YAML |
| cases.bottom.reference_loads.RR | `superstructure.auger_levels.bottom.static_leg_loads_N.RR` | 70281.81 | YAML |

정의:

- `z_support_m`: support plane in body z: z_ground - lift (frame mode)
- `h_m`: CoM height above the support plane (frame: z_c - z_support; ground: z_c)
- `d_m`: signed horizontal distance CoM xy -> edge line, + inside (m)
- `tip_angle_deg`: static tipping angle about the edge, atan2(d, h) (deg)
- `margin_m`: signed distance of the gravity projection of the CoM (tilted body) from the edge line, + inside (m)
- `tilt`: roll phi about x, pitch theta about y, R = R_y(theta) R_x(phi); pitch>0 nose (+x) down, roll>0 left (+y) up; g_b = g (sin th, -cos th sin ph, -cos th cos ph)
- `forces_N`: leg normal force along body z, rigid plate on vertical springs k_i, F_i = k_i (c0 + c1 x_i + c2 y_i), sum F = N, moments about the CoM projection
- `com_offset_from_vertex_mean_m`: CoM xy minus the mean of the hull vertices (m)
- `com_offset_from_area_centroid_m`: CoM xy minus the area centroid of the polygon (m)
- `direction`: edge label from the dominant component of the outward normal (+x front, -x rear, +y left, -y right)
