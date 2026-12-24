#!/usr/bin/env python3
"""Draw the Macro-Actuator charts from the raw CSV and JSON data.

Usage (needs matplotlib and numpy):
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
from matplotlib.patheffects import withStroke

PERF_DIR = Path(__file__).resolve().parent
RAW_DIR = PERF_DIR / "raw"
CHARTS_DIR = PERF_DIR / "charts"

RED, INK, GREY, LIGHT = "#C8161B", "#111111", "#6B6B6B", "#A8A8A8"  # one accent; the rest is told apart by shade and dash

plt.rcParams.update({
    "figure.constrained_layout.use": True,
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": LIGHT,
    "axes.labelcolor": "#444444",
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#E6E6E6",
    "grid.linewidth": 0.7,
    "xtick.color": "#444444",
    "ytick.color": "#444444",
    "lines.linewidth": 2.0,
    "lines.markersize": 6.5,
    "savefig.dpi": 300,
})


def load_csv(name: str) -> list[dict[str, str]]:
    with open(RAW_DIR / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def column(rows: list[dict[str, str]], name: str) -> np.ndarray:
    return np.array([float(r[name]) for r in rows])


def label(ax, text: str, x: float, y: float, dx: float = 7, dy: float = 0, ha: str = "left", color: str = INK) -> None:
    """Text next to a point (offset in points), with a white edge so lines never cut through it."""
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=8.5,
                color=color, path_effects=[withStroke(linewidth=3, foreground="white")])


def frame(ax, title: str, xlabel: str, ylabel: str, xlim: tuple, ylim: tuple) -> None:
    ax.set(xlabel=xlabel, ylabel=ylabel, xlim=xlim, ylim=ylim)
    ax.set_title(title)


def plot_overview(summary: dict) -> None:
    friction, gear = summary["friction_and_inertia"], summary["gear_ratio_and_accuracy"]["measured_optical_ratio_3rev"]["value"]
    fig, axes = plt.subplots(3, 2, figsize=(9, 10.4))
    fig.get_layout_engine().set(h_pad=0.12, w_pad=0.08)

    # (a) Top speed without load
    ax = axes[0, 0]
    rows, speeds = load_csv("no_load_speed.csv"), summary["speed_and_back_emf"]
    for sign, color, key, text, dy in ((1, RED, "fwd", "forward", 0), (-1, INK, "rev", "reverse", -7)):
        run = [r for r in rows if float(r["dir"]) == sign]
        t = column(run, "t_s") - float(run[0]["t_s"])
        if sign > 0:
            asked = column(run, "cmd_motor_turns_s") * 2 * math.pi / gear
            ax.plot(t, asked, color=GREY, linewidth=1.5, linestyle=(0, (4, 3)))
            label(ax, "speed asked for", 7.3, asked[-1], 7, 1, "left", GREY)
        ax.plot(t, abs(column(run, "vel_out_rad_s")), color=color, linewidth=1.6)
        top = speeds[f"measured_no_load_speed_48V_{key}_rad_s"]["value"]
        label(ax, f"{text}: {top:.2f} rad/s", 7.3, top, 7, dy)
    frame(ax, "(a) Top speed without load, 48 V", "Time (s)", "Output speed (rad/s)", (0, 12), (0, 14.5))
    ax.set_xticks(range(0, 8))

    # (b) Friction without load
    ax = axes[0, 1]
    levels = friction["friction_levels"]
    speed = np.array([lv["speed"] for lv in levels])
    noise = [0.5 * math.hypot(lv["noise_forward"], lv["noise_backward"]) for lv in levels]
    coulomb, viscous = friction["coulomb_friction_Nm"]["value"], friction["viscous_damping_Nms_per_rad"]["value"]
    ax.errorbar(speed, [lv["friction"] for lv in levels], yerr=noise, fmt="o", color=RED, markeredgecolor="white",
                ecolor=LIGHT, elinewidth=1.4, capsize=3)
    ax.plot([0, 6.4], [coulomb, coulomb + viscous * 6.4], color=INK, linewidth=1.4)
    label(ax, f"fit: {coulomb:.2f} + {viscous:.3f} × speed", 3.0, coulomb + viscous * 3.0, 8, -13)
    frame(ax, "(b) Friction without load", "Output speed (rad/s)", "Friction torque (N·m)", (0, 6.5), (0, 2.8))

    # (c) Wind-up against a rigid stop
    ax = axes[1, 0]
    rows = load_csv("stall_22A.csv")
    load = column(rows, "torque_est_Nm")
    peak = int(np.argmax(load))
    for name, color, text, at, dx, ha in (("enc_deflection_deg", GREY, "with arm\nand rig flex", peak + 1, 8, "left"),
                                          ("pure_gearbox_twist_deg", RED, "gearbox\nonly", peak - 2, -9, "right")):
        angle = column(rows, name)
        ax.plot(angle[:peak + 1], load[:peak + 1], color=color)
        ax.plot(angle[peak:], load[peak:], color=color, linewidth=1.5, linestyle=(0, (4, 3)))
        label(ax, text, angle[at], load[at], dx, 0, ha)
    label(ax, "solid: loading\ndashed: unloading", 5.8, 7, 0, 0, "right", GREY)
    frame(ax, "(c) Wind-up against a rigid stop", "Angle (deg)", "Torque from motor current (N·m)", (0, 5.9), (0, 70))

    # (d) Reflected inertia
    ax = axes[1, 1]
    swings = friction["inertia_swings"]
    hz = np.array([sw["frequency"] for sw in swings])
    apparent = np.array([sw["apparent_inertia"] for sw in swings])
    inertia = friction["reflected_inertia_armature_kgm2"]["value"]
    spring = float(np.mean((apparent - inertia) * (2 * math.pi * hz) ** 2))  # the part that fades with frequency
    x = np.linspace(0.8, 3.2, 100)
    ax.plot(x, inertia + spring / (2 * math.pi * x) ** 2, color=INK, linewidth=1.4)
    ax.axhline(inertia, color=INK, linewidth=1.2, linestyle=(0, (4, 3)))
    ax.plot(hz, apparent, "o", color=RED, markeredgecolor="white")
    label(ax, f"rotor and gearbox alone: {inertia:.4f} kg·m²", 0.86, inertia, 0, -9)
    label(ax, "one swing per point", hz[0], apparent[0], 10, 4)
    frame(ax, "(d) Reflected inertia", "Swing frequency (Hz)", "Apparent inertia (kg·m²)", (0.8, 3.2), (0.202, 0.212))

    # (e) Position steps
    ax = axes[2, 0]
    rows = load_csv("step_response_bare.csv")
    rise = {s["name"]: s["rise_time_10_90_ms"] for s in summary["step_response_bare_flange"]["steps"]}
    for degrees, color in ((90, RED), (30, INK), (10, GREY)):
        case = f"bare_{degrees}deg_fwd"
        points = [r for r in rows if r["case"] == case and -0.03 <= float(r["t_s"]) <= 0.65]
        ax.plot(column(points, "t_s") * 1000, column(points, "angle_deg"), color=color)
        label(ax, f"{degrees}° step: {rise[case]:.0f} ms rise", 640, degrees, 0, 9, "right")
    frame(ax, "(e) Position steps, bare output", "Time (ms)", "Output angle (deg)", (-20, 650), (-4, 104))

    # (f) Heating at 15 A
    ax = axes[2, 1]
    rows = load_csv("thermal_15A_150s.csv")
    t, fet = column(rows, "t_s"), column(rows, "fet_temp_C")
    resistance = column(rows, "power_W") / (1.5 * column(rows, "iq_meas_A") ** 2)
    slope, start = np.polyfit(t, resistance, 1)
    start += slope * t[0]
    copper = (resistance / start - 1) / 0.00393  # copper gains 0.393 % resistance per °C
    trend = slope * (t - t[0]) / start / 0.00393
    ax.plot(t, copper, ".", color=LIGHT, markersize=3.5)
    ax.plot(t, trend, color=INK)
    ax.plot(t, fet - fet[0], color=RED)
    label(ax, f"motor winding: about +{trend[-1]:.0f} °C\n(estimated from resistance)", 3, 39, 0, 0)
    label(ax, f"driver FETs: +{fet[-1] - fet[0]:.1f} °C\n(thermistor)", 150, 3.4, 0, 0, "right")
    frame(ax, "(f) Heating while holding 15 A", "Time (s)", "Temperature rise (°C)", (0, 152), (-4, 44))

    fig.savefig(CHARTS_DIR / "performance_overview.png")
    plt.close(fig)


def plot_torque_speed(summary: dict, model: dict) -> None:
    speed_data = summary["speed_and_back_emf"]
    top_speed = speed_data["measured_no_load_speed_48V_mean_rad_s"]["value"]
    drag = (speed_data["measured_no_load_current_48V_A"]["value"]
            * summary["torque_and_stiffness"]["output_torque_constant_Nm_per_A"]["value"])
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4.1))
    fig.get_layout_engine().set(w_pad=0.08)
    dashed, dotted = (0, (5, 2.5)), (0, (1.2, 1.6))
    limit = model["extra"]["torque_speed_curves_22A"]["48.0V_bench"][0]["torque_Nm"]  # the same at every voltage
    for key, text, color, style, side in (("48.0V_bench", "48 V", RED, "-", 1), ("44.4V_12S", "44.4 V\n(12S)", INK, dashed, -1),
                                          ("24.0V", "24 V", GREY, "-", 1), ("22.2V_6S", "22.2 V\n(6S)", INK, dotted, -1)):
        corner = model["extra"]["voltage_operating_points"][key]["corner_speed_22A_rad_s"]
        falling = [p for p in model["extra"]["torque_speed_curves_22A"][key] if p["speed_rad_s"] > corner]
        w = np.array([corner] + [p["speed_rad_s"] for p in falling])
        torque = np.array([limit] + [p["torque_Nm"] for p in falling])
        left.plot([0, corner], [limit, limit], color=LIGHT, zorder=1.5)  # one shared line up to the last corner
        right.plot([0, corner], [0, corner * limit], color=LIGHT, zorder=1.5)
        left.plot(w, torque, color=color, linestyle=style)
        right.plot(w, w * torque, color=color, linestyle=style)
        right.plot(corner, corner * limit, "o", color=color, markeredgecolor="white")
        middle = np.interp(-32, -torque, w)
        label(left, text, middle, 32, 6 * side, 6 * side, "left" if side > 0 else "right")
        label(right, f"{text.splitlines()[0]}: {corner * limit:.0f} W", corner, corner * limit, -8, 6, "right")
    left.plot(top_speed, drag, "o", color=RED, markeredgecolor="white", clip_on=False)
    label(left, f"measured\nwithout load:\n{top_speed:.2f} rad/s", top_speed, drag, 9, 8)
    net = summary["torque_and_stiffness"]["net_stall_torque_22A_Nm"]["value"]
    left.plot([0, 3.4], [net, net], color=RED, linestyle=(0, (4, 3)), linewidth=1.5)
    label(left, f"at the output:\nabout {net:.0f} N·m", 0.1, net, 0, 15)
    frame(left, "Torque before gearbox friction, 22 A limit", "Output speed (rad/s)", "Torque (N·m)", (0, 15), (0, 74))
    frame(right, "Mechanical power before gearbox friction", "Output speed (rad/s)", "Power (W)", (0, 13), (0, 700))
    fig.savefig(CHARTS_DIR / "torque_speed_envelope.png")
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(exist_ok=True)
    summary = json.loads((PERF_DIR / "bench-summary.json").read_text(encoding="utf-8"))
    model = json.loads((PERF_DIR / "simulation-model.json").read_text(encoding="utf-8"))
    plot_overview(summary)
    plot_torque_speed(summary, model)
    print(f"Charts saved in {CHARTS_DIR}")


if __name__ == "__main__":
    main()
