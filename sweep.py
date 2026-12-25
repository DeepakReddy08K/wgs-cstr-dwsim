"""
Temperature sweep for the isothermal WGS CSTR.

Writes:
  results/wgs_sweep.csv
  results/wgs_conversion.png
  results/wgs_duty.png

Basis: 1 mol/s CO fed, steam:CO = 1.5, W/F = 200 g catalyst per (mol/s) CO.
"""
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import wgs_cstr as m

W_OVER_F = 200.0       # g catalyst per (mol/s) CO fed
DH_RXN = -41.166       # kJ per mol CO converted (DWSIM: -41166 kJ/kmol)
OUT = "results"
os.makedirs(OUT, exist_ok=True)

T_C = np.arange(300, 501, 5)
rows = []
for tc in T_C:
    T = tc + 273.15
    x_eq = m.equilibrium_conversion(T)
    x = m.cstr_conversion(T, W_OVER_F)
    duty_kW = -m.F_CO0 * x * DH_RXN      # kW per mol/s CO fed; positive = heat removed
    rows.append({
        "T_C": tc,
        "T_K": T,
        "K_eq": m.K_eq(T),
        "X_eq": x_eq,
        "X_CSTR": x,
        "Q_removed_kW_per_molps": duty_kW,
    })

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/wgs_sweep.csv", index=False)

i_opt = df["X_CSTR"].idxmax()
print(df.iloc[[0, len(df) // 2, -1]].round(4).to_string(index=False))
print(f"\nOptimum (isothermal CSTR, W/F = {W_OVER_F:.0f} g s/mol): "
      f"T = {df.loc[i_opt, 'T_C']} C, X = {df.loc[i_opt, 'X_CSTR']:.4f}")

# Conversion plot
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(df["T_C"], df["X_eq"], "k--", label="Equilibrium X_eq")
ax.plot(df["T_C"], df["X_CSTR"], "b-", label="CSTR X (kinetic)")
ax.axvline(df.loc[i_opt, "T_C"], color="gray", ls=":", label="Optimum")
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("CO conversion")
ax.set_title("WGS isothermal CSTR: conversion vs temperature")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/wgs_conversion.png", dpi=150)
plt.close(fig)

# Duty plot
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(df["T_C"], df["Q_removed_kW_per_molps"], "r-")
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("Heat removed (kW per mol/s CO)")
ax.set_title("Reactor cooling duty vs temperature")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/wgs_duty.png", dpi=150)
plt.close(fig)

print(f"\nSaved {OUT}/wgs_sweep.csv, wgs_conversion.png, wgs_duty.png")