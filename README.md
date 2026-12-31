# Macro-Actuator

An open-source, high-torque robot actuator. It pairs a 36:1 cycloidal gearbox with CNC aluminium 7075 discs, an Eaglepower 8308 90KV brushless motor and an MKS XDrive Mini (ODrive v3.6) FOC controller.

![Exploded view of the Macro-Actuator](macroexploded.png)

| Stall torque (`22 A`) | No-load speed (`48 V`) | Mass | Size | Parts cost |
|---|---|---|---|---|
| `65.5 N·m` `[CALC]` | `11.7 rad/s` (`112 RPM`) `[MEAS]` | `1.11 kg` `[MEAS]` | `124 × 124 × 81.4 mm` `[MEAS]` | `$212.30` `[CALC]` |

Gearbox friction takes part of the stall torque: about `41 N·m` reaches the output `[CALC]`, worked out from tests at lower loads. Every other torque on this page is before gearbox friction, because it is calculated from motor current at `2.98 N·m/A`.

**Build it:** [CAD assembly (STEP)](Macro%20Actuator%201-36.step) · [bill of materials](BOM.csv) · [build journal](JOURNAL.md)

Every number is tagged by source: `[MEAS]` measured on our bench, `[CALC]` calculated from measurements, `[DS]` from a datasheet.

## Bench performance

![Six charts: top speed without load, friction against speed, wind-up under load, reflected inertia, position steps, and heating at 15 A](performance/charts/performance_overview.png)

### Specifications

| Metric | Value | Source | Notes |
|---|---|---|---|
| Gear ratio | `36.02 : 1` (nominal `36:1`) | `[MEAS]` | Camera check over 3 output turns (`108` motor turns, `+0.05%`) |
| Torque constant, output side | `2.98 N·m/A` | `[MEAS]` | Hanging weights moved up and down with [FOC Actuator Bench](https://github.com/Island-Machines/foc-actuator-bench). Averaging both directions cancels gearbox friction |
| Stall torque (`22 A`) | `65.5 N·m` | `[CALC]` | The controller held `21.98 A` at `79.3 W` `[MEAS]` |
| Torque density | `59 N·m/kg` | `[CALC]` | `65.5 N·m` at `1.11 kg` |
| Motor constant | `7.36 N·m/√W` | `[CALC]` | `65.5 N·m` at `79.3 W` of input power |
| No-load speed (`48 V`) | `11.68 rad/s` (`111.5 RPM`) | `[MEAS]` | Mean of `11.85` forward and `11.51` reverse, at `2.11 A` (chart a) |
| Reflected inertia (`armature`) | `0.2045 kg·m²` | `[MEAS]` | Swings at `1.08`, `1.62` and `2.43 Hz` (chart d) |
| Friction without load (`frictionloss`) | `0.760 ± 0.012 N·m` | `[MEAS]` | `0.255 A`; 8 speeds from `0.3` to `6.0 rad/s`, both directions (chart b) |
| Viscous damping (`damping`) | `0.246 ± 0.016 N·m·s/rad` | `[MEAS]` | Same test |
| Torque ripple (`0.85 rad/s`) | `0.62 N·m` RMS, `2.40 N·m` peak to peak | `[MEAS]` | Over one full output turn (2nd to 98th percentile) |
| Gearbox stiffness | `1,373 N·m/rad` | `[MEAS]` | Arm and rig flex removed by camera (chart c). `990` at `18–42 N·m`, `1,841` at `42–65.5 N·m` |
| Repeatability (`1σ`) | `±0.009°` at `45°`, `±0.012°` at `90°` | `[MEAS]` | Same direction, 5 cycles per angle |
| Lost motion on reversal | `0.40°` unloaded, `0.09°` preloaded | `[MEAS]` | At `90°` and `45°` |
| Phase resistance, inductance | `0.1166 Ω`, `57.0 µH` | `[MEAS]` | Controller calibration; `20` pole pairs, `14-bit` AS5047P encoder |

### Torque and speed

![Torque against speed and power against speed at 48, 44.4, 24 and 22.2 V with a 22 A limit](performance/charts/torque_speed_envelope.png)

Full torque holds up to the corner speed, then falls as the motor runs out of voltage.

| Supply | Zero-torque speed | Corner speed (`22 A`) | Peak power before gearbox friction |
|---|---|---|---|
| `48 V` (bench) | `11.82 rad/s` (`112.9 RPM`) | `9.53 rad/s` (`91.0 RPM`) | `624 W` |
| `44.4 V` (12S battery) | `10.95 rad/s` (`104.6 RPM`) | `8.74 rad/s` (`83.4 RPM`) | `573 W` |
| `24 V` | `5.92 rad/s` (`56.5 RPM`) | `4.19 rad/s` (`40.0 RPM`) | `275 W` |
| `22.2 V` (6S battery) | `5.47 rad/s` (`52.3 RPM`) | `3.79 rad/s` (`36.2 RPM`) | `249 W` |

All `[CALC]` from the measured motor model and the ODrive's `0.8/√3` voltage limit. The real no-load run at `48 V` reached `11.68 rad/s` `[MEAS]`.

### Position steps

Measured at `48 V` with the ODrive's gains at `pos_gain = 12.0`, `vel_gain = 0.1667` and `vel_integrator_gain = 0.3333`. Each row is the mean of both directions.

| Setup | Step | Rise (`10–90%`) | Settling (`2%`) | Overshoot | Peak speed | Peak current |
|---|---|---|---|---|---|---|
| Bare output, `22 A` limit | `10°` | `175 ms` | `388 ms` | `0.01%` | `1.87 rad/s` | `18.1 A` |
| Bare output, `22 A` limit | `30°` | `177 ms` | `366 ms` | `0.00%` | `5.40 rad/s` | `19.1 A` |
| Bare output, `22 A` limit | `90°` | `189 ms` | `370 ms` | `0.00%` | `10.66 rad/s` | `21.0 A` |
| `200 mm` arm, `15 A` limit | `10°` | `178 ms` | `413 ms` | `0.00%` | `1.80 rad/s` | `12.3 A` |
| `200 mm` arm, `15 A` limit | `30°` | `182 ms` | `365 ms` | `0.00%` | `5.10 rad/s` | `13.1 A` |
| `200 mm` arm, `15 A` limit | `90°` | `267 ms` | `448 ms` | `0.00%` | `5.28 rad/s` | `13.1 A` |

### Heating

Holding `15 A` against a rigid stop for `148 s`, at `41.6 W` of mean input power (chart f):

- **Driver:** the FETs warmed by `13.8 °C` (`42.6 → 56.4 °C`) with a time constant of `99 s` `[MEAS]`. The board already sat at `41–45 °C`; from there, about `22–24 A` held continuously settles at `80 °C` `[CALC]`. That leaves almost no margin at `22 A`, so cool the driver or keep the average current lower.
- **Motor:** the winding warmed by about `34 °C`, estimated from its `13%` rise in resistance `[CALC]`; no thermistor is fitted. It was still climbing steadily at the end, so a safe continuous current is not known yet.

### Camera check

![Four photos: the test arm at 10 degrees and at 130 degrees, the arm blocked at 22 A, and the marked output flange used for the gear ratio](performance/charts/optical_validation.jpg)

A fixed 1080p camera filmed the output and the housing, so the results don't rely on the motor's encoder alone.

- **a, b: position.** The arm at `10°` and `130°`, tracked for repeatability and lost motion.
- **c: stiffness.** Blocked at `22 A`, the encoder moved `4.47°`. The camera showed `1.19°` of that was the arm, table and housing flexing, which leaves `3.27°` of twist in the gearbox.
- **d: gear ratio.** A marker followed over 3 output turns gave `36.02 : 1`, with `0.21°` of error back at the start.

## Simulation model

[simulation-model.json](performance/simulation-model.json) holds the measured values for robot simulators, exported in the format of [FOC Actuator Bench](https://github.com/Island-Machines/foc-actuator-bench). `armature`, `frictionloss` and `damping` are MuJoCo's names, and [Island Studio](https://github.com/Island-Machines/island-studio) uses the same three. Speeds are for a `22.2 V` battery; the file also has `24 V`, `44.4 V` and `48 V`.

```json
{
  "gear_ratio": 36.0184,
  "torque_constant": 2.98,
  "peak_torque": 65.56,
  "no_load_speed": 5.4741,
  "corner_speed": 3.7906,
  "armature": 0.20449,
  "frictionloss": 0.7603,
  "damping": 0.2461,
  "stiffness": 1373.1
}
```

`torque_constant` and `peak_torque` are before gearbox friction, and simulators don't model friction that grows with load. **Limit the simulated joint to about `41 N·m`** so it can't push harder than the real one.

## Files

| Path | Contents |
|---|---|
| [performance/bench-summary.json](performance/bench-summary.json) | Every result with its source tag |
| [performance/simulation-model.json](performance/simulation-model.json) | Simulation model with torque-speed curves for four voltages |
| [performance/plot_results.py](performance/plot_results.py) | Redraws the charts: `python performance/plot_results.py` (needs `matplotlib` and `numpy`) |
| [raw/stall_22A.csv](performance/raw/stall_22A.csv) | Stall from `0` to `22 A` and back, with the camera's twist readings |
| [raw/friction_sweep.csv](performance/raw/friction_sweep.csv) | Friction at 8 speeds, both directions |
| [raw/inertia_swings.csv](performance/raw/inertia_swings.csv) | Swings at 3 frequencies |
| [raw/no_load_speed.csv](performance/raw/no_load_speed.csv) | Speed ramp at `48 V` without load, both directions |
| [raw/step_response_bare.csv](performance/raw/step_response_bare.csv) | Steps of `10°`, `30°` and `90°`, bare output |
| [raw/step_response_200mm_arm.csv](performance/raw/step_response_200mm_arm.csv) | The same steps with the `200 mm` arm |
| [raw/thermal_15A_150s.csv](performance/raw/thermal_15A_150s.csv) | Temperature and power while holding `15 A` |

## Test conditions

- **Setup:** MKS XDrive Mini at `48 V`, telemetry at `250–340 Hz`, analysed with FOC Actuator Bench. Tested on 15 December 2026.
- **Encoder alignment:** the board's saved offset (`12800`) was about `76°` out electrically. All data was taken after correcting it to `12628` (within `0.5°`). Check yours if the motor draws more current than expected.
- **Not measured yet:** torque at the output at `22 A`, motor winding temperature (needs a thermistor on `axis0.motor_thermistor`), and backlash with the output clamped.

## License

Copyright (c) 2026 Island Machines.

This repository is licensed under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license for non-commercial, educational, and research use. See [LICENSE](LICENSE).

Commercial manufacturing, resale, or commercial derivative use requires a separate written commercial license from Island Machines. See [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md) or contact **hello@islandmachines.dev**. No express or implied patent or industrial design rights are granted.

Contributions are governed by [CLA.md](CLA.md) (see [CONTRIBUTING.md](CONTRIBUTING.md)).

Building your own Macro actuator for non-commercial use? Please name your workshop as the maker. You can credit Island Machines™ and describe compatibility with Luma-1™ without implying official endorsement. See our [brand guidelines](https://github.com/Island-Machines/.github/blob/main/profile/README.md#brand-use).
