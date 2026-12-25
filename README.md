# Water-Gas Shift Reaction in a CSTR: DWSIM Simulation

Steady-state simulation of the reversible water-gas shift (WGS) reaction in a continuous stirred-tank reactor (CSTR) using DWSIM, to find the operating temperature that gives the best CO conversion.

**Reaction:** CO + H₂O ⇌ CO₂ + H₂ (exothermic, reversible)

> **Status: In progress.** Simulation setup and results are being added.

## Objective
- Model the WGS reaction in a CSTR using literature kinetics
- Study how reactor temperature affects CO conversion
- Identify the optimal operating temperature, balancing reaction rate against the equilibrium limit

## Approach
1. Define components and the thermodynamic package in DWSIM
2. Enter the reversible reaction kinetics (Arrhenius rate constants for the forward and reverse reactions) from the literature
3. Set up the feed (CO, H₂O, composition, flow rate, pressure) and the CSTR (fixed volume)
4. Run a temperature sweep and record CO conversion at each temperature
5. Plot conversion vs. temperature and identify the optimum

## Tools
- DWSIM (process simulation)
- Python (data handling and plots)

## Repository Structure (planned)
```
wgs-cstr-dwsim/
├── simulation/   # DWSIM flowsheet (.dwxmz)
├── data/         # temperature sweep results
├── plots/        # conversion vs. temperature
└── README.md
```

## Results
*To be added after the simulation is completed.*

## Kinetics Reference
*Literature source to be added.*

## Author
Kondakindi Deepak Reddy
