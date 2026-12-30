# Water-Gas Shift CSTR: Python Model and DWSIM Simulation

This project models the water-gas shift (WGS) reaction, CO + H₂O ⇌ CO₂ + H₂, in an isothermal continuous stirred-tank reactor (CSTR). It finds the temperature that gives the highest CO conversion for a fixed catalyst loading. The kinetic model is solved in Python and cross-checked with a DWSIM flowsheet.

**Result:** at W/F = 200 g·s/mol, conversion peaks at about **385 °C, X_CO ≈ 0.88**. The DWSIM sweep agrees with the Python model to within 0.15 percentage points across 300–600 °C.

## Problem

For a reversible exothermic reaction in a fixed-size reactor, two effects compete:

- **Kinetics:** the rate rises with temperature, so a hotter reactor approaches equilibrium faster.
- **Thermodynamics:** equilibrium conversion falls as temperature rises (the reaction releases heat).

At low temperature the reactor is kinetically limited. At high temperature conversion follows the equilibrium curve. The best conversion lies near the crossover, which is the optimum temperature this project finds.

## Method

**1. Equilibrium.** The equilibrium constant is taken from the Moe correlation, K = exp(4577.8/T − 4.33), with T in K. For a feed of 1 mol/s CO and 1.5 mol/s H₂O, the equilibrium conversion X_eq solves

K = X² / [(1 − X)(1.5 − X)]

**2. Kinetics.** The rate law is the power-law form with an approach-to-equilibrium term from Kraussler & Hofbauer (2017), Table 3 (improved model for Fe/Cr catalysts):

r = k₀ · exp(−Eₐ/RT) · p_CO^1.77 · p_H₂O^0.23 · p_CO₂^−0.17 · p_H₂^−0.12 · (1 − K_MAL/K)

with k₀ = 117.8 mol·g⁻¹·Pa⁻¹·⁷¹·s⁻¹, Eₐ = 126.6 kJ/mol, and partial pressures in Pa. The rate is per gram of catalyst. K_MAL is the actual product-to-reactant ratio. The paper's K_g is replaced by the Moe K (see limitations).

**3. Reactor.** For an isothermal CSTR, F_CO0 · X = r(X, T) · W, where W is the catalyst mass. The equation is solved numerically for X at each temperature.

**4. Heat duty.** The heat removed is Q = F_CO0 · X · |ΔH|, about 41 kJ per mol of CO converted.

**5. DWSIM.** The same reaction is entered as a Kinetic reaction, with the rate constants converted to per m³ of reactor using the catalyst bulk density of 1240 kg/m³ (Kraussler & Hofbauer, 1.24 kg/dm³). The CSTR is isothermal at the sweep temperature.

## Basis

| Item | Value |
|---|---|
| Feed | 1.0 mol/s CO, 1.5 mol/s H₂O (steam:CO = 1.5), 1 atm |
| Temperature | 300–500 °C (sweep), 400 °C (base case) |
| Catalyst loading | W/F = 200 g catalyst per mol/s CO fed |
| Catalyst bulk density | 1240 kg/m³ |
| DWSIM reactor volume | 0.0001613 m³ (= 0.200 kg ÷ 1240 kg/m³) |
| DWSIM reactor headspace | 0.001 m³ |
| DWSIM catalyst amount | 0 kg (ignored for Kinetic reactions) |
| Property package (DWSIM) | Peng-Robinson |

## Results

### Python model and sweep (W/F = 200 g·s/mol)

| T (°C) | X_eq | X_CSTR | Heat removed (kW per mol/s CO) |
|---|---|---|---|
| 300 | 0.957 | 0.684 | 28.1 |
| 350 | 0.9 (interpolated) | 0.854 | — |
| 400 | 0.890 | 0.878 | 36.1 |
| 500 | 0.808 | 0.808 | 33.2 |

**Optimum on the 5 °C grid: 385 °C, X_CSTR = 0.8795.** The peak is flat: conversion varies by less than 0.3 percentage points between 380 and 400 °C, so the optimum is known to about ±10 °C.

Full tables: `results/wgs_sweep.csv`, `results/wgs_conversion.png`, `results/wgs_duty.png`.

### DWSIM sweep (dwsim/dwsim_sweep.csv)

DWSIM values were recorded at the same volume and headspace as the Python run.

| T (°C) | X DWSIM | X Python | Difference (points) |
|---|---|---|---|
| 300 | 0.6825 | 0.6838 | −0.13 |
| 350 | 0.8523 | 0.8538 | −0.15 |
| 380 | 0.8773 | 0.8788 | −0.15 |
| 385 | 0.8780 | 0.8795 | −0.15 |
| 390 | 0.8780 | 0.8795 | −0.15 |
| 400 | 0.8761 | 0.8776 | −0.15 |
| 450 | 0.8465 | 0.8479 | −0.13 |
| 500 | 0.8064 | 0.8075 | −0.12 |
| 550 | 0.7653 | 0.7663 | −0.10 |
| 600 | 0.7255 | 0.7263 | −0.08 |

DWSIM is consistently about 0.15 points lower. The likely cause is the trace CO₂ and H₂ (1×10⁻⁵ mole fraction) in the DWSIM feed, which the Python model does not have. This has not been confirmed.

DWSIM heat duty is about 0.93 × X × 41.2 kW at every temperature. The difference comes from evaluating ΔH at reactor temperature rather than 298 K.

### Low-volume kinetic test (below equilibrium)

At W = 0.2 g catalyst per mol/s CO (volume 1.613×10⁻⁷ m³), where the reactor is clearly kinetically limited:

| | Python | DWSIM |
|---|---|---|
| X_CO at 400 °C | 0.2508 | 0.2509 |
| Water conversion | 0.167 | 0.167 |
| Heat removed | ≈ 10.3 kW (scaled) | 9.56 kW |

This agrees to within 0.01 points and confirms that the rate law, the per-gram to per-m³ conversion and the CSTR solver are consistent between the two tools.

### Sensitivity to catalyst loading

At W/F = 1000 g·s/mol, the optimum moves to about 360 °C with X ≈ 0.905. Higher catalyst loading moves the peak to lower temperature.

## Assumptions and limitations

- Isothermal operation, ideal mixing, 1 atm.
- The rate law was fitted to biomass-derived product gas near atmospheric pressure, with a steam-to-dry-gas ratio of about 1.5. Applying it to a CO + steam feed is an extrapolation.
- The rate constants, orders, activation energy and bulk density were checked against Table 3 of Kraussler & Hofbauer (2017). The K_g term in the paper is computed from thermodynamic data; here it is replaced by the Moe correlation. At 673 K the two agree closely (outlet K ≈ 11.6 from DWSIM vs Moe 11.8), but the approximation has not been checked over the full range.
- The Moe correlation is valid for roughly 600–1200 K, which covers the sweep. Its citation is to be confirmed.
- The optimum temperature depends on W/F. It is reported here for W/F = 200 g·s/mol only.
- The DWSIM feed includes trace CO₂ and H₂ (1×10⁻⁵), which accounts for the small offset from Python.
- In DWSIM, the catalyst amount is not used for Kinetic reactions and is set to 0 kg. The reactor volume and headspace are set as listed in the Basis table.
- The reverse-direction parameters used in DWSIM (A′ and E′) were derived from the forward law and K(T), and the derivation is checked by the agreement of the two models.
- The DWSIM Heat_duty uses enthalpies at reactor temperature; ΔH is referenced at 298 K, so the two differ by a few percent.

## Repository structure

```
wgs-cstr-dwsim/
├── wgs_cstr.py          # model: K(T), equilibrium conversion, rate law, CSTR solver
├── sweep.py             # temperature sweep, saves CSV and plots
├── requirements.txt     # Python dependencies
├── results/             # Python outputs: wgs_sweep.csv and plots
└── dwsim/
    ├── wgs_cstr.dwxmz   # DWSIM flowsheet (base case, 400 °C)
    ├── dwsim_sweep.csv  # DWSIM sweep results
    └── screenshots/     # optional flowsheet and reaction screenshots
```

## How to run

Python model and sweep:

```bash
pip install -r requirements.txt
python wgs_cstr.py      # 200 g table
python sweep.py         # sweep, optimum, CSV and plots
```

DWSIM: open `dwsim/wgs_cstr.dwxmz` in DWSIM 10.2.9 or later. The reaction is under Simulation Settings → Reactions. Set the CSTR's outlet temperature and reactor volume on its General tab.

## References

1. Kraussler, M., & Hofbauer, H. (2017). Development and experimental validation of a water gas shift kinetic model for Fe-/Cr-based catalysts processing product gas from biomass steam gasification. *Biomass Conversion and Biorefinery*, 7, 153–165. https://doi.org/10.1007/s13399-016-0215-9 (volume and page numbers to be confirmed against the journal page)
2. Moe, J. M. (1962). Design of water-gas shift reactors. *Chemical Engineering Progress*, 58(3), 33–36. (citation from memory; to be confirmed)