# Macro-Actuator

A high-torque, open-source robotic actuator featuring a 36:1 CNC Aluminium 7075 cycloidal reduction drive paired with an Eaglepower 8308 90KV brushless motor and an MKS XDrive Mini (ODrive v3.6) FOC controller.

![Exploded view of the Macro-Actuator](macroexploded.jpeg)

Download the CAD assembly at [Macro Actuator 1-36.step](Macro%20Actuator%201-36.step), full bill of materials at [BOM.csv](BOM.csv), and build log at [JOURNAL.md](JOURNAL.md).

## Bench Performance

![Macro-Actuator 36:1 bench performance overview](performance/charts/performance_overview.png)

All figures below are tagged by source: `[MEAS]` bench-measured, `[CALC]` derived from measured values, and `[DS]` from component specifications.

### Specifications

| Metric | Value | Source | Conditions / Notes |
|---|---|---|---|
| Gear ratio | `36.02 : 1` (nominal `36:1`) | `[MEAS]` | Optical 3-revolution check (`108` motor turns, `+0.05%`) |
| Output torque constant ($K_{\text{out}}$) | `2.98 N·m/A` | `[MEAS]` | Lever-arm force-gauge calibration ([JOURNAL.md](JOURNAL.md#L152)) |
| Rated stall torque (`22 A`) | `65.5 N·m` | `[CALC]` | `21.98 A` stall verified electrically (`79.3 W` at `48.0 V`) `[MEAS]` |
| Torque density | `59.0 N·m/kg` | `[CALC]` | At `65.5 N·m` / `1.11 kg` |
| Motor constant (output) | `7.35 N·m/√W` | `[CALC]` | `65.5 N·m` at `79.3 W` stall input power |
| No-load speed (`48.0 V` bench) | `11.68 rad/s` (`111.5 RPM`) | `[MEAS]` | Bidirectional mean (`11.85` fwd / `11.51` rev, `2.11 A`) |
| No-load speed (`22.2 V` 6S) | `5.47 rad/s` (`52.3 RPM`) | `[CALC]` | Scaled via measured back-EMF under ODrive `0.8/√3` SVM limit |
| Corner speed (`22.2 V` 6S, `22 A`) | `3.79 rad/s` (`36.2 RPM`) | `[CALC]` | Full `65.5 N·m` available up to corner speed |
| Reflected inertia (`armature`) | `0.2045 kg·m²` | `[MEAS]` | 3-frequency sinusoidal swing (`1.08 / 1.62 / 2.43 Hz`), `0.15%` spread |
| Coulomb friction (`frictionloss`) | `0.760 ± 0.012 N·m` | `[MEAS]` | `1.16%` of rated torque (`0.255 A` across `0.3–6.0 rad/s`) |
| Viscous damping (`damping`) | `0.246 ± 0.016 N·m·s/rad` | `[MEAS]` | Bidirectional steady-speed sweep (`8` levels) |
| Cyclic torque ripple (`0.85 rad/s`) | `0.62 N·m` RMS (`2.40 N·m` p-p) | `[MEAS]` | Full `360°` output revolution (`2–98%` peak-to-peak) |
| Gearbox torsional stiffness | `1,373 N·m/rad` (`24.0 N·m/deg`) | `[MEAS]` | Optical pure twist (`990 N·m/rad` `18–42 N·m`; `1,841 N·m/rad` `42–65.5 N·m`) |
| Unidirectional repeatability (`1σ`) | `±0.009°` (`45°`), `±0.012°` (`90°`) | `[MEAS]` | Optical tracking over `5` bidirectional cycles per angle |
| Unloaded bidirectional lost motion | `0.40°` (`23.8 arcmin`) | `[MEAS]` | Pure gearbox reversal gap at `90°` vertical (`0.09°` preloaded at `45°`) |
| Phase resistance / inductance | `0.1166 Ω` / `57.0 µH` | `[MEAS]` | Controller calibration (`20` pole pairs, `16,384 CPR` AS5047P SPI) |
| Mass / envelope | `1.11 kg` / `124 × 124 × 81.4 mm` | `[MEAS]` | Assembled actuator with CNC Al 7075 discs and MKS XDrive Mini |
| BOM cost | `$212.30 USD` | `[CALC]` | Sum of [BOM.csv](BOM.csv) |

### Torque-Speed Envelope

![Torque-speed and mechanical output power envelope](performance/charts/torque_speed_envelope.png)

| Supply voltage | Zero-torque speed | Corner speed (`22 A`) | Peak mech. power (`22 A`) | Basis |
|---|---|---|---|---|
| `48.0 V` (bench / 12S) | `11.82 rad/s` (`112.9 RPM`) | `9.53 rad/s` (`91.0 RPM`) | `614 W` | `[MEAS]` ceiling `11.68 rad/s` at `47.95 V` |
| `24.0 V` | `5.92 rad/s` (`56.5 RPM`) | `4.19 rad/s` (`40.0 RPM`) | `275 W` | `[CALC]` from measured motor model |
| `22.2 V` (6S LiPo) | `5.47 rad/s` (`52.3 RPM`) | `3.79 rad/s` (`36.2 RPM`) | `241 W` | `[CALC]` from measured motor model |

### Closed-Loop Position Step Response

Measured at `48.0 V` with default ODrive position gains (`pos_gain = 12.0`, `vel_gain = 0.1667`, `vel_integrator_gain = 0.3333`) and `250 Hz` telemetry:

| Configuration | Step | Rise time (`10–90%`) | Settling time (`2%`) | Overshoot | Peak output speed | Peak current |
|---|---|---|---|---|---|---|
| Bare output flange (`22 A`, `60 t/s` lim) | `10°` | `175 ms` | `388 ms` | `0.01%` | `1.87 rad/s` | `18.1 A` |
| Bare output flange (`22 A`, `60 t/s` lim) | `30°` | `177 ms` | `366 ms` | `0.00%` | `5.40 rad/s` | `19.1 A` |
| Bare output flange (`22 A`, `60 t/s` lim) | `90°` | `189 ms` | `371 ms` | `0.00%` | `10.66 rad/s` | `21.0 A` |
| `200 mm` test arm (`15 A`, `30 t/s` lim) | `10° / 30° / 90°` | `179 / 182 / 267 ms` | `413 / 365 / 448 ms` | `0.00%` | `1.80 / 5.10 / 5.28 rad/s` | `12.3–13.1 A` |

### Thermal Behaviour (`15 A` Stall, `150 s`)

Holding `15.0 A` (`~44.7 N·m`, `41.6 W` mean bus power) against a rigid stop for `150 s`:

- **Driver power stage (FET thermistor `[MEAS]`):** Rose `+13.8 °C` (`42.2 → 56.4 °C`) with a first-order thermal time constant of `τ = 98.6 s` (not extrapolated). Projected continuous driver current at `80 °C` FET (`25 °C` ambient) is `~30 A` `[CALC]`, so the MKS XDrive Mini FET stage is not the thermal bottleneck at `22 A`.
- **Motor winding estimate (`[CALC]`):** No motor thermistor is wired (`motor_thermistor.config.enabled = 0`). Bus resistance ($P / 1.5 I_q^2$) rose `+11.2%` between `t = 10 s` and `t = 145 s`, corresponding to an estimated `~+28 °C` copper winding rise in `140 s` at `15 A` stall ($\alpha_{\text{Cu}} = 0.00393/\text{°C}$).

### External Optical Verification

![External 1080p optical bench validation](performance/charts/optical_validation.png)

A fixed 1080p camera recorded output-flange and housing motion during every test:

- **Stiffness separation:** At `22.0 A` (`~65.5 N·m`), motor-side encoder deflection reached `4.47°`. Sub-pixel image registration measured `0.46°` of `200 mm` arm/table flex and `0.74°` of housing reaction twist (`1.19°` total external compliance), isolating `3.27°` of pure internal cycloidal gearbox wind-up (`1,373 N·m/rad` vs `949 N·m/rad` encoder-only).
- **Gear ratio:** Tracking a marker on the bare output flange over `3` complete revolutions (`108` motor turns) verified `36.02 : 1` (`+0.05%` vs nominal `36:1`) with `0.21°` return-to-zero error.

## Simulation Model (MuJoCo / Isla Studio)

Ready-to-use actuator parameters for `22.2 V` (6S) operation are exported in [performance/simulation-model.json](performance/simulation-model.json) (compatible with [FOC Actuator Bench](https://github.com/Island-Machines/foc-actuator-bench) and [Isla Studio](https://github.com/Island-Machines/isla-studio)):

```json
{
  "gear_ratio": 36.0184,
  "torque_constant": 2.98,
  "peak_torque": 65.56,
  "no_load_speed": 5.4743,
  "corner_speed": 3.7901,
  "armature": 0.20449,
  "frictionloss": 0.7603,
  "damping": 0.2461,
  "stiffness": 1373.1
}
```

## Raw Data and Files

| Path | Contents |
|---|---|
| [performance/plot_results.py](performance/plot_results.py) | Reproducible `matplotlib` script to regenerate the performance plots from raw CSV/JSON |
| [performance/simulation-model.json](performance/simulation-model.json) | Simulation-ready model (`22.2 V`, `24.0 V`, `48.0 V` envelopes) |
| [performance/bench-summary.json](performance/bench-summary.json) | Complete structured summary of all tests with source tags |
| [performance/raw/stall_22A.csv](performance/raw/stall_22A.csv) | `0 → 22 A → 0` stall load/unload loop with optical twist separation |
| [performance/raw/friction_sweep.csv](performance/raw/friction_sweep.csv) | `8`-speed bidirectional friction and damping samples |
| [performance/raw/inertia_swings.csv](performance/raw/inertia_swings.csv) | `3`-frequency sinusoidal excitation samples (`1.08 / 1.62 / 2.43 Hz`) |
| [performance/raw/no_load_speed.csv](performance/raw/no_load_speed.csv) | `48.0 V` bidirectional no-load speed ramp and coast-down |
| [performance/raw/step_response_bare.csv](performance/raw/step_response_bare.csv) | Bare-flange `10° / 30° / 90°` step response trajectories |
| [performance/raw/step_response_200mm_arm.csv](performance/raw/step_response_200mm_arm.csv) | `200 mm` arm `10° / 30° / 90°` step response trajectories |
| [performance/raw/thermal_15A_150s.csv](performance/raw/thermal_15A_150s.csv) | `150 s` thermal step telemetry at `15 A` stall |

## Test Conditions and Remaining Measurements

- **Controller and software:** Tested on MKS XDrive Mini (ODrive v3.6-56V) at `48.0 V` using [FOC Actuator Bench](https://github.com/Island-Machines/foc-actuator-bench) analysis routines plus 1080p optical tracking.
- **Encoder phase alignment:** During pre-test diagnostics, the board's stored `encoder.config.offset` (`12800`) showed a `~76°` electrical commutation phase lag (visible as large $d$-axis back-EMF integral voltage). All bench data above was collected after aligning the offset to `12628` (`< 0.5°` electrical error, $V_d \approx 0\text{ V}$).
- **Not yet measured directly:** Direct motor-winding temperature (requires wiring an NTC thermistor to `axis0.motor_thermistor`) and bidirectional rigidly clamped backlash under reversing torque (unloaded optical lost motion of `0.40°` is reported instead).

## License

MIT. See [LICENSE](LICENSE).
