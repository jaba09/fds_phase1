# Phase 7 · Where the room and domain balances diverge

The 20 cm archive reproduces the 401.354 kJ room residual. It persists after startup. The final 30 s account for 113.265 kJ, of which 104.005 kJ comes from the difference between domain convective export and doorway enthalpy export. During that interval the storage difference is −3.062 kJ. Prioritize export diagnostics over changes to the heater ramp.

## Accounting identity

All entries are signed kJ over 120 s. Let N be nominal input, S the heater estimate from the point flux times 0.16 m² assuming uniform heating, D the outward doorway integral and E the ambient-relative room storage change. C, V, T and H integrate the domain HRR columns Q_COND, Q_CONV, Q_TOTAL and Q_ENTH respectively.

| Term in N − D − E | kJ |
|---|---:|
| N − S | −6.401 |
| S − C | 38.091 |
| C + V − T | 0.000 |
| T − H | 16.889 |
| H − E | 171.984 |
| −V − D | 180.792 |
| Total | 401.354 |

The last two differences sum to 352.775 kJ. This identity reconciles the reported numbers algebraically. It cannot identify a physical loss. The domain includes exterior gas and the doorway passage beyond x = 3.6 m. The two budgets use different diagnostic quantities and surfaces. The archive lacks independent exterior energy inventories and matched flux components. Assigning the whole difference to exterior storage or to a doorway correction would be unjustified.

## Checks and limitations

Run `python3 -B scripts/energy_bridge.py` from the project root with a fresh results/phase7 directory. The script exclusively creates bridge.csv. Times are seconds, other columns kJ. The Phase 4 instrumented run passed completion and warning checks. All 3,308 timestamps per stream agree within 10 microseconds. Each rate uses its own preceding interval, with partial bins at window boundaries. Inventory endpoints use linear interpolation. The four disjoint windows reproduce each full integral within 1e-6 kJ. All room residuals match Phase 4 within 0.001 kJ.

* Replacing the nominal heater with the measured estimate raises the gap to 407.755 kJ. The ramp difference occurs entirely in the first window.
* Integrating door samples as linear point data changes export by −1.733 kJ. This sensitivity check does not bound all sampling errors. The 40-face sum differs from the whole door by 0.0000021 kJ.
* Raw room enthalpy increases 1,997.115 kJ. Subtracting the mass-dependent ambient contribution of 33.319 kJ gives 1,963.796 kJ, consistent with the [door flux convention](../phase3/README.md).
* Eleven horizontal devices integrate signed enthalpy over each plane. A single vertical slice cannot recover opposing vertical mass or heat flows across a whole plane. Finer grids lack matching inventories. Gross recirculation and grid dependence remain unresolved.

Retain the baseline. Before calibration, measure exterior storage independently and compare simultaneous fluxes at the room opening, passage exit and outer boundaries with consistent enthalpy references. Record sign-separated vertical exchange on matching planes. No experimental validation.
