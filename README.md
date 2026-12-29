# Water-Gas Shift CSTR: Python Model and DWSIM Simulation

This project models the water-gas shift (WGS) reaction in an isothermal continuous stirred-tank reactor (CSTR) to examine how CO conversion depends on temperature. The kinetic model is solved in Python and cross-checked with a DWSIM flowsheet.

**Reaction:** CO + H₂O ⇌ CO₂ + H₂ (ΔH ≈ −41 kJ/mol, exothermic, reversible)

**Status:** Phase 2 (Python model) complete. DWSIM base case at 400 °C complete. Temperature sweep and rate-constant verification pending. See [Results](#results) and [Next steps](#next-steps).

## Problem

For a reversible exothermic reaction in a fixed-size reactor, two effects compete:

- **Kinetics:** the rate constant rises with temperature, so a hotter reactor approaches equilibrium faster.
- **Thermodynamics:** equilibrium conversion falls as temperature rises.

At low temperature the reactor is kinetically limited. At high temperature it is limited by equilibrium. The best conversion lies near the crossover, which is the optimum temperature this project looks for.

## Method

**1. Equilibrium.** The equilibrium constant is taken from the Moe correlation, K = exp(4577.8/T − 4.33), with T in K. For a feed of 1 mol/s CO and 1.5 mol/s H₂O, the equilibrium conversion X_eq solves

K = X² / [(1 − X)(1.5 − X)]

**2. Kinetics.** The rate law is the power-law form with an approach-to-equilibrium term from Kraussler & Hofbauer (2017), *Biomass Conversion and Biorefinery* 7, 153–165, DOI [10.1007/s13399-016-0215-9](https://doi.org/10.1007/s13399-016-0215-9). The model used is the improved model for Fe/Cr catalysts:

r = k₀ · exp(−Eₐ/RT) · p_CO^1.77 · p_H₂O^0.23 · p_CO₂^−0.17 · p_H₂^−0.12 · (1 − K_MAL/K_g)

with k₀ = 117.8 mol·g⁻¹·Pa⁻¹·⁷¹·s⁻¹, Eₐ = 126.6 kJ/mol, partial pressures in Pa. K_MAL is the actual product-to-reactant ratio. The paper's K_g term is treated here as equal to the Moe K (not yet confirmed; see limitations).

**3. Reactor.** For an isothermal CSTR, F_CO0 · X = r(X, T) · W, where W is the catalyst mass and r is per gram of catalyst. The equation is solved numerically for X at each temperature.

**4. Heat duty.** The heat removed is Q = F_CO0 · X · |ΔH|, about 41 kJ per mol of CO converted.

**5. DWSIM.** The same reaction is entered as a Kinetic reaction in DWSIM, with the rate constants converted to per m³ of reactor using a catalyst bulk density of 1240 kg/m³ (not yet verified against the paper). The CSTR is set to isothermal operation at the sweep temperature, with feed and reactor parameters as listed below.

## Basis

| Item | Value |
|---|---|
| Feed | 1.0 mol/s CO, 1.5 mol/s H₂O (steam:CO = 1.5), 1 atm |
| Temperature | 300–500 °C (sweep), 400 °C (base case) |
| Catalyst loading | W/F = 200 g catalyst per mol/s CO fed |
| Catalyst bulk density | 1240 kg/m³ |
| DWSIM reactor volume | 0.0001613 m³ (= 0.200 kg / 1240 kg/m³) |
| DWSIM reactor headspace | 0.001 m³ (used only as a positive value; see results) |
| Property package (DWSIM) | Peng-Robinson |

## Assumptions and limitations

- Isothermal operation, ideal mixing, 1 atm.
- The rate law was fitted to biomass-derived product gas near atmospheric pressure, with a steam-to-dry-gas ratio of about 1.5. Applying it to a CO + steam feed is an extrapolation.
- The rate constants and orders were taken from the paper as reported in an open-access copy and have not yet been checked against the full paper's units and K_g definition.
- The Python rate at the inlet gives a much faster rate than typical shift catalysts, so the rate magnitude is still unresolved. Until it is, the absolute conversions and the optimum temperature should be treated as provisional.
- The bulk density (1240 kg/m³) and the mapping of the paper's per-gram rate to per-m³ volumes have not been verified.
- In DWSIM, the catalyst amount field is not used for a Kinetic reaction. It is ignored and set to 0 kg.
- Moe's correlation is valid for roughly 600–1200 K, which covers the sweep.
- The reverse-direction parameters used in DWSIM (A′ and E′) were derived from the forward law and K(T).
- The DWSIM Heat_duty uses enthalpies at the reactor temperature; the ΔH value is referenced at 298 K, so the two differ by a few percent.

## Results

### Base case, 400 °C

**Status: equilibrium-adjacent, rate constants not yet verified.**

| Quantity | Python | DWSIM |
|---|---|---|
| CO conversion | 0.878 | 0.876 |
| Equilibrium conversion (Moe) | 0.890 | 0.890 (from outlet K ≈ 11.6 vs Moe 11.8) |
| Heat removed | ≈ 36 kW (ΔH × X) | 33.4 kW |

DWSIM settings for this run: reactor volume 0.0001613 m³, headspace 0.001 m³, catalyst amount 0 kg (not used by the kinetic reaction), outlet temperature 673.15 K, isothermal.

The agreement between the two models at 400 °C (0.876 vs 0.878) shows that the two implementations match at this condition. Because the outlet is close to equilibrium, this result does not test the rate law. A test below equilibrium is planned (see next steps).

### Temperature sweep

*Pending.* The Python sweep (`python sweep.py`) produces `results/wgs_sweep.csv` and the conversion and duty plots. The DWSIM sweep will be added after the rate constants are verified.

## Repository structure

```
wgs-cstr-dwsim/
├── wgs_cstr.py       # model: K(T), equilibrium conversion, rate law, CSTR solver
├── sweep.py          # temperature sweep, saves CSV and plots
├── requirements.txt  # Python dependencies
├── results/          # generated CSV and plots
├── dwsim/            # DWSIM flowsheet (wgs_cstr.dwxmz) and screenshots
└── README.md
```

## How to run

Python model and sweep:

```bash
pip install -r requirements.txt
python sweep.py
```

This writes `results/wgs_sweep.csv`, `results/wgs_conversion.png` and `results/wgs_duty.png`.

DWSIM: open `dwsim/wgs_cstr.dwxmz` in DWSIM 10.2.9 or later. Use the Simulation Settings → Reactions tab to view the reaction, and the CSTR's General tab to set the outlet temperature and volume.

## Next steps

1. Verify k₀, Eₐ, the orders, the units, K_g and the bulk density against the full paper.
2. Run a low-volume test below equilibrium in both Python and DWSIM (reactor volume reduced by ≥ 1000×, same headspace), and compare conversions.
3. Run the DWSIM temperature sweep (300–500 °C) with fixed volume and headspace, and compare with `results/wgs_sweep.csv`.
4. Update the Results section with the verified values.
5. Add an adiabatic case using the energy balance (future work).

## References

1. Kraussler, M., & Hofbauer, H. (2017). Development and experimental validation of a water gas shift kinetic model for Fe-/Cr-based catalysts processing product gas from biomass steam gasification. *Biomass Conversion and Biorefinery*, 7, 153–165. https://doi.org/10.1007/s13399-016-0215-9 (volume and pages to be confirmed against the journal page)
2. Moe, J. M. (1962). Design of water-gas shift reactors. *Chemical Engineering Progress*, 58(3), 33–36. (citation from memory; to be confirmed)