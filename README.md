# Water-Gas Shift CSTR: Python Model and DWSIM Simulation

This project models the water-gas shift (WGS) reaction in an isothermal continuous stirred-tank reactor (CSTR) to find the reactor temperature that gives the highest CO conversion. The kinetic model is solved in Python and cross-checked with a DWSIM flowsheet.

**Reaction:** CO + H₂O ⇌ CO₂ + H₂ (ΔH ≈ −41 kJ/mol, exothermic, reversible)

## Problem

For a reversible exothermic reaction in a fixed-size reactor, two effects compete:

- **Kinetics:** the rate constant rises with temperature, so higher temperature speeds up the approach to equilibrium.
- **Thermodynamics:** equilibrium conversion falls as temperature rises.

At low temperature the reactor is kinetically limited. At high temperature it is limited by equilibrium. The best conversion lies at the crossover, which is the optimum temperature this project looks for.

## Method

**1. Equilibrium.** The equilibrium constant is taken from the Moe correlation, K = exp(4577.8/T − 4.33), with T in K. For a feed of 1 mol CO and 1.5 mol H₂O, the equilibrium conversion X_eq solves K = X² / [(1 − X)(1.5 − X)].

**2. Kinetics.** The rate law is the power-law form with approach to equilibrium from Kraussler & Hofbauer (2017), *Biomass Conversion and Biorefinery* 7, 153–165, DOI [10.1007/s13399-016-0215-9](https://doi.org/10.1007/s13399-016-0215-9). The rate constant is k₀ = 117.8 with Eₐ = 126.6 kJ/mol (per gram of catalyst, partial pressures in Pa), and the orders are 1.77 (CO), 0.23 (H₂O), −0.17 (CO₂) and −0.12 (H₂).

**3. Reactor.** For an isothermal CSTR, F_CO0 · X = r(X, T) · W, where W is the catalyst mass. The equation is solved numerically for X at each temperature.

**4. Heat duty.** The heat to be removed is Q = −F_CO0 · X · ΔH, which is about 41 kW per mol/s of CO converted.

## Assumptions and limitations

- Isothermal operation, ideal mixing, 1 atm.
- The rate law was fitted to biomass-derived product gas near atmospheric pressure with a steam-to-gas ratio of about 1.5. Applying it to a CO + steam feed is an extrapolation.
- Moe's correlation is valid for roughly 600–1200 K, which covers the 300–500 °C sweep.
- The reverse-direction parameters used in DWSIM were derived from the forward rate law and K(T).

## Repository structure

```
wgs-cstr-dwsim/
├── wgs_cstr.py       # model: K(T), equilibrium conversion, rate law, CSTR solver
├── sweep.py          # temperature sweep, saves CSV and plots
├── requirements.txt  # Python dependencies
├── results/          # generated CSV and plots
└── dwsim/            # DWSIM flowsheet file and screenshots
```

## How to run

```bash
pip install -r requirements.txt
python sweep.py
```

This writes `results/wgs_sweep.csv`, `results/wgs_conversion.png` and `results/wgs_duty.png`.

## Results

*To be added after the DWSIM validation and temperature sweep.*

## Next steps

- Validate the DWSIM flowsheet against the Python model at several temperatures.
- Add a sensitivity study on the steam-to-CO ratio and catalyst loading.
- Add an adiabatic case with the energy balance.

## References

1. Kraussler, M., & Hofbauer, H. (2017). *Biomass Conversion and Biorefinery*, 7, 153–165. https://doi.org/10.1007/s13399-016-0215-9
2. Moe, J. M. (1962). Design of water-gas shift reactors. *Chemical Engineering Progress*, 58(3), 33–36.