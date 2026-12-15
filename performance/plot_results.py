#!/usr/bin/env python3
"""Regenerate Macro-Actuator bench performance plots from raw CSV and JSON data.

Usage:
    python performance/plot_results.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PERF_DIR = Path(__file__).resolve().parent
RAW_DIR = PERF_DIR / "raw"
CHARTS_DIR = PERF_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Clean publication-style matplotlib defaults (white background, crisp axes, readable labels)
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.9,
    "axes.grid": True,
    "grid.color": "#cccccc",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.7,
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.0,
    "legend.framealpha": 0.92,
    "legend.edgecolor": "#cccccc",
    "savefig.dpi": 300,
    "savefig.facecolor": "white",
})


def load_csv(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plot_overview(summary: dict, sim_model: dict) -> None:
    stall_rows = load_csv(RAW_DIR / "stall_22A.csv")
    step_rows = load_csv(RAW_DIR / "step_response_bare.csv")
    therm_rows = load_csv(RAW_DIR / "thermal_15A_150s.csv")

    kt_out = summary["torque_and_stiffness"]["output_torque_constant_Nm_per_A"]["value"]
    curves = sim_model["extra"]["torque_speed_curves_22A"]

    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.6), constrained_layout=True)
    fig.suptitle(
        "Macro-Actuator (36:1 Cycloidal, Eaglepower 8308 90KV, MKS XDrive Mini) — Bench Characterization",
        fontsize=12,
        fontweight="bold",
        color="#111111",
    )

    # (a) Torque-Speed Envelope
    ax = axes[0, 0]
    for key, label, color, ls, lw in [
        ("48.0V_bench", "48.0 V bench [CALC from MEAS]", "#1f77b4", "-", 2.0),
        ("24.0V", "24.0 V [CALC]", "#2ca02c", "--", 1.6),
        ("22.2V_6S", "22.2 V (6S) [CALC]", "#ff7f0e", ":", 1.8),
    ]:
        xs = [p["speed_rad_s"] for p in curves[key]]
        ys = [p["torque_Nm"] for p in curves[key]]
        ax.plot(xs, ys, label=label, color=color, linestyle=ls, linewidth=lw)
    nls_48 = summary["speed_and_back_emf"]["measured_no_load_speed_48V_mean_rad_s"]["value"]
    i_nl = summary["speed_and_back_emf"]["measured_no_load_current_48V_A"]["value"]
    t_stall = summary["torque_and_stiffness"]["rated_stall_torque_22A_Nm"]["value"]
    ax.scatter([0.0, nls_48], [t_stall, i_nl * kt_out], color="#d62728", zorder=5, s=36,
               label="48.0 V bench anchor [MEAS]")
    ax.set_title("(a) Torque–Speed Envelope (22 A Limit)")
    ax.set_xlabel("Output angular velocity (rad/s)")
    ax.set_ylabel("Output torque (N·m)")
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 74)
    ax.legend(loc="lower left")

    # (b) Friction & Viscous Damping
    ax = axes[0, 1]
    fi = summary["friction_and_inertia"]
    levels = fi["friction_levels"]
    spds = np.array([lv["speed"] for lv in levels])
    frics = np.array([lv["friction"] for lv in levels])
    errs = np.array([0.5 * math.hypot(lv["noise_forward"], lv["noise_backward"]) for lv in levels])
    tc = fi["coulomb_friction_Nm"]["value"]
    bv = fi["viscous_damping_Nms_per_rad"]["value"]
    x_line = np.linspace(0, 6.4, 100)
    ax.errorbar(spds, frics, yerr=errs, fmt="o", color="#1f77b4", ecolor="#555555",
                elinewidth=1.0, capsize=3, markersize=5, label="Measured (8 speeds)")
    ax.plot(x_line, tc + bv * x_line, color="#d62728", linewidth=1.8,
            label=f"Fit: {tc:.3f} + {bv:.3f} ω ($R^2$={fi['friction_r_squared']:.2f})")
    ax.set_title("(b) Friction and Viscous Damping")
    ax.set_xlabel("Output angular velocity (rad/s)")
    ax.set_ylabel("Friction torque (N·m)")
    ax.set_xlim(0, 6.5)
    ax.set_ylim(0, 2.5)
    ax.legend(loc="upper left")

    # (c) Stall Compliance & Hysteresis
    ax = axes[0, 2]
    up = [r for r in stall_rows if r["phase"] == "up"]
    dn = [r for r in stall_rows if r["phase"] == "dn"]
    t_up = [float(r["torque_est_Nm"]) for r in up]
    t_dn = [t_up[-1]] + [float(r["torque_est_Nm"]) for r in dn]
    gbx_up = [float(r["pure_gearbox_twist_deg"]) for r in up]
    gbx_dn = [gbx_up[-1]] + [float(r["pure_gearbox_twist_deg"]) for r in dn]
    enc_up = [float(r["enc_deflection_deg"]) for r in up]
    enc_dn = [enc_up[-1]] + [float(r["enc_deflection_deg"]) for r in dn]

    ax.plot(gbx_up, t_up, "-o", color="#1f77b4", markersize=3.5, linewidth=1.8, label="Pure gearbox load (optical)")
    ax.plot(gbx_dn, t_dn, "--", color="#1f77b4", linewidth=1.3, alpha=0.8, label="Pure gearbox unload")
    ax.plot(enc_up, t_up, "-s", color="#7f7f7f", markersize=3.0, linewidth=1.4, label="Encoder total (incl. arm/rig)")
    ax.plot(enc_dn, t_dn, ":", color="#7f7f7f", linewidth=1.2, alpha=0.8)
    ax.set_title("(c) Stall Torsional Stiffness and Hysteresis")
    ax.set_xlabel("Angular deflection (deg)")
    ax.set_ylabel("Output torque (N·m)")
    ax.set_xlim(0, 4.9)
    ax.set_ylim(0, 72)
    ax.legend(loc="upper left")

    # (d) Reflected Inertia (3-Frequency Swing)
    ax = axes[1, 0]
    swings = fi["inertia_swings"]
    fs = [sw["frequency"] for sw in swings]
    js = [sw["apparent_inertia"] for sw in swings]
    j_fit = fi["reflected_inertia_armature_kgm2"]["value"]
    spread = fi["reflected_inertia_armature_kgm2"]["spread_pct"]
    ax.axhline(0.10, color="#7f7f7f", linestyle="--", linewidth=1.2, label="Prior estimate (0.100 kg·m²)")
    ax.axhline(j_fit, color="#d62728", linestyle="-", linewidth=1.6,
               label=f"Fitted armature: {j_fit:.4f} kg·m² ({spread:.2f}% spread)")
    ax.plot(fs, js, "o", color="#1f77b4", markersize=7, zorder=5, label="Measured per frequency")
    for fx, jy in zip(fs, js):
        ax.annotate(f"{jy:.4f}", (fx, jy), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8, color="#222222")
    ax.set_title("(d) Reflected Inertia (3-Frequency Swing)")
    ax.set_xlabel("Sinusoidal excitation frequency (Hz)")
    ax.set_ylabel("Reflected inertia (kg·m²)")
    ax.set_xlim(0.8, 2.7)
    ax.set_ylim(0.0, 0.27)
    ax.legend(loc="lower right")

    # (e) Closed-Loop Step Response (Bare Flange)
    ax = axes[1, 1]
    for case, label, color in [
        ("bare_90deg_fwd", "90° step (190 ms rise, 0.0% ov.)", "#d62728"),
        ("bare_30deg_fwd", "30° step (175 ms rise, 0.0% ov.)", "#1f77b4"),
        ("bare_10deg_fwd", "10° step (174 ms rise, 0.0% ov.)", "#2ca02c"),
    ]:
        pts = [(float(r["t_s"]) * 1000.0, float(r["angle_deg"])) for r in step_rows
               if r["case"] == case and -25.0 <= float(r["t_s"]) * 1000.0 <= 650.0]
        ts = [p[0] for p in pts]
        angs = [p[1] for p in pts]
        ax.plot(ts, angs, color=color, linewidth=1.8, label=label)
    for tgt in (10, 30, 90):
        ax.axhline(tgt, color="#aaaaaa", linestyle=":", linewidth=0.8)
    ax.set_title("(e) Closed-Loop Step Response (Bare Output)")
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Output angle (deg)")
    ax.set_xlim(-20, 650)
    ax.set_ylim(-5, 102)
    ax.legend(loc="center right")

    # (f) Thermal Step Response (15 A Stall, 150 s)
    ax = axes[1, 2]
    th = summary["thermal_15A_150s"]
    ts = np.array([float(r["t_s"]) for r in therm_rows])
    temps = np.array([float(r["fet_temp_C"]) for r in therm_rows])
    pwrs = np.array([float(r["power_W"]) for r in therm_rows])
    tau = th["time_constant_s"]
    # Reconstruct 1st-order exponential fit over the measured interval
    # Fit T(t) = a + b*(1 - exp(-(t-t0)/tau))
    x_exp = 1.0 - np.exp(-(ts - ts[0]) / tau)
    (a_fit, b_fit), *_ = np.linalg.lstsq(np.column_stack([np.ones_like(x_exp), x_exp]), temps, rcond=None)
    t_fit = a_fit + b_fit * x_exp

    l1, = ax.plot(ts, temps, color="#d62728", linewidth=1.8, label="Driver FET temp [MEAS]")
    l2, = ax.plot(ts, t_fit, "--", color="#222222", linewidth=1.2, label=f"1st-order fit (τ = {tau:.1f} s)")
    ax.set_title("(f) Thermal Step at 15 A Stall (150 s)")
    ax.set_xlabel("Elapsed time (s)")
    ax.set_ylabel("Driver FET temperature (°C)", color="#d62728")
    ax.tick_params(axis="y", labelcolor="#d62728")
    ax.set_xlim(0, 155)
    ax.set_ylim(40, 60)

    ax2 = ax.twinx()
    ax2.grid(False)
    l3, = ax2.plot(ts, pwrs, color="#1f77b4", linewidth=1.2, alpha=0.75, label="DC bus power [MEAS]")
    ax2.set_ylabel("Electrical bus power (W)", color="#1f77b4")
    ax2.tick_params(axis="y", labelcolor="#1f77b4")
    ax2.set_ylim(34, 48)
    ax.legend([l1, l2, l3], [l1.get_label(), l2.get_label(), l3.get_label()], loc="lower right", fontsize=7.6)

    out_path = CHARTS_DIR / "performance_overview.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved {out_path}")


def plot_torque_speed(summary: dict, sim_model: dict) -> None:
    kt_out = summary["torque_and_stiffness"]["output_torque_constant_Nm_per_A"]["value"]
    curves = sim_model["extra"]["torque_speed_curves_22A"]
    nls_48 = summary["speed_and_back_emf"]["measured_no_load_speed_48V_mean_rad_s"]["value"]
    nls_48_rpm = summary["speed_and_back_emf"]["measured_no_load_speed_48V_mean_rpm"]["value"]
    i_nl = summary["speed_and_back_emf"]["measured_no_load_current_48V_A"]["value"]
    t_stall = summary["torque_and_stiffness"]["rated_stall_torque_22A_Nm"]["value"]

    fig, ax = plt.subplots(figsize=(8.6, 5.0), constrained_layout=True)
    ax2 = ax.twinx()
    ax2.grid(False)

    lines = []
    for key, label, color, ls, lw in [
        ("48.0V_bench", "48.0 V bench — Torque (corner 9.53 rad/s)", "#1f77b4", "-", 2.2),
        ("24.0V", "24.0 V — Torque (corner 4.19 rad/s)", "#2ca02c", "--", 1.8),
        ("22.2V_6S", "22.2 V (6S) — Torque (corner 3.79 rad/s)", "#ff7f0e", "-.", 1.8),
    ]:
        xs = np.array([p["speed_rad_s"] for p in curves[key]])
        ts = np.array([p["torque_Nm"] for p in curves[key]])
        ps = xs * ts
        l_t, = ax.plot(xs, ts, color=color, linestyle=ls, linewidth=lw, label=label)
        lines.append(l_t)
        if key in ("48.0V_bench", "22.2V_6S"):
            plbl = f"{key.split('_')[0]} — Mech. power (peak {ps.max():.0f} W)"
            l_p, = ax2.plot(xs, ps, color=color, linestyle=":", linewidth=1.4, alpha=0.85, label=plbl)
            lines.append(l_p)

    s_pt = ax.scatter([0.0, nls_48], [t_stall, i_nl * kt_out], color="#d62728", s=48, zorder=6,
                      label="48.0 V bench measured anchors")
    ax.annotate(f"22.0 A stall verified\n({t_stall:.1f} N·m, 79.3 W)",
                xy=(0.0, t_stall), xytext=(0.45, t_stall + 3.2),
                fontsize=8.2, color="#222222")
    ax.annotate(f"Measured 48.0 V no-load\n{nls_48:.2f} rad/s ({nls_48_rpm:.1f} RPM)",
                xy=(nls_48, i_nl * kt_out), xytext=(nls_48 - 3.6, i_nl * kt_out + 6.5),
                arrowprops={"arrowstyle": "->", "color": "#d62728", "lw": 1.0},
                fontsize=8.2, color="#222222")

    ax.set_title("Macro-Actuator 36:1 — Torque–Speed and Mechanical Power Envelope (22 A Limit)")
    ax.set_xlabel("Output angular velocity (rad/s)")
    ax.set_ylabel("Output torque (N·m)")
    ax2.set_ylabel("Mechanical output power (W)", color="#444444")
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 76)
    ax2.set_ylim(0, 760)
    lines.append(s_pt)
    ax.legend(lines, [l.get_label() for l in lines], loc="center", bbox_to_anchor=(0.66, 0.34), fontsize=7.6)

    out_path = CHARTS_DIR / "torque_speed_envelope.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved {out_path}")


def main() -> None:
    summary = json.loads((PERF_DIR / "bench-summary.json").read_text(encoding="utf-8"))
    sim_model = json.loads((PERF_DIR / "simulation-model.json").read_text(encoding="utf-8"))
    plot_overview(summary, sim_model)
    plot_torque_speed(summary, sim_model)


if __name__ == "__main__":
    main()
