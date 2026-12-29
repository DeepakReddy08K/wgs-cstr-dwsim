"""
Water-gas shift (CO + H2O <=> CO2 + H2) in an isothermal CSTR.

Rate law (power law with approach to equilibrium), Fe/Cr HTS catalyst:
  Kraussler & Hofbauer, Biomass Conv. Bioref. 7, 153-165 (2017),
  DOI 10.1007/s13399-016-0215-9, Table 3 (improved model)
  r [mol/(g_cat s)] = k0 exp(-Ea/RT) pCO^1.77 pH2O^0.23 pCO2^-0.17 pH2^-0.12
                      * (1 - K_MAL/K)
  Partial pressures in Pa.

Equilibrium constant: Moe correlation, K = exp(4577.8/T - 4.33), T in K.
K is used in place of the paper's K_g (not yet confirmed against the paper).

Basis: 1 mol/s CO fed, steam:CO = 1.5, catalyst mass W in grams.
"""
import sys

import numpy as np
from scipy.optimize import brentq

R = 8.314               # J/mol/K
K0 = 117.8              # mol/(g_cat s Pa^1.71)
EA = 126.6e3            # J/mol
A_CO, B_H2O, C_CO2, D_H2 = 1.77, 0.23, -0.17, -0.12

P_TOT = 101325.0        # Pa (1 atm)
STEAM_TO_CO = 1.5       # mol H2O per mol CO in the feed
F_CO0 = 1.0             # mol/s CO fed
BULK_DENSITY = 1.24e6   # g/m3 (1.24 kg/dm3)
W_DEFAULT = 200.0       # g catalyst per 1 mol/s CO (project basis)


def K_eq(T):
    """Equilibrium constant from the Moe correlation (T in K)."""
    return np.exp(4577.8 / T - 4.33)


def rate_per_g(X, T):
    """Rate in mol/(g_cat s) at outlet CO conversion X (equimolar reaction)."""
    n_tot = F_CO0 * (1.0 + STEAM_TO_CO)     # moles unchanged by the reaction
    y_co = F_CO0 * (1 - X) / n_tot
    y_h2o = F_CO0 * (STEAM_TO_CO - X) / n_tot
    y_co2 = F_CO0 * X / n_tot
    y_h2 = F_CO0 * X / n_tot
    p = np.array([y_co, y_h2o, y_co2, y_h2]) * P_TOT
    k = K0 * np.exp(-EA / (R * T))
    k_mal = (p[2] * p[3]) / (p[0] * p[1])
    return (k * p[0] ** A_CO * p[1] ** B_H2O * p[2] ** C_CO2 * p[3] ** D_H2
            * (1 - k_mal / K_eq(T)))


def equilibrium_conversion(T):
    """Solve K = X^2 / ((1 - X)(S - X)) for X, with S = steam-to-CO ratio."""
    f = lambda X: X**2 - K_eq(T) * (1 - X) * (STEAM_TO_CO - X)
    return brentq(f, 1e-9, 1 - 1e-9)


def cstr_conversion(T, W_cat):
    """Isothermal CSTR design equation: F_CO0 * X = r(X, T) * W. Solve for X."""
    X_eq = equilibrium_conversion(T)
    f = lambda X: F_CO0 * X - rate_per_g(X, T) * W_cat
    # The rate goes to zero at X_eq, so the root lies strictly below it.
    return brentq(f, 1e-9, X_eq * (1 - 1e-9))


if __name__ == "__main__":
    W = float(sys.argv[1]) if len(sys.argv) > 1 else W_DEFAULT   # g catalyst
    print(f"Catalyst mass {W:g} g -> reactor volume {W / BULK_DENSITY * 1e3:.3g} L")
    print(f"{'T (C)':>6} {'K':>8} {'X_eq':>8} {'X_CSTR':>8}")
    for T_C in range(300, 520, 20):
        T = T_C + 273.15
        print(f"{T_C:>6} {K_eq(T):>8.2f} {equilibrium_conversion(T):>8.3f} "
              f"{cstr_conversion(T, W):>8.3f}")