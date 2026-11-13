# Validation

## Current evidence - 2026-11-12

- ERC: 0 errors, 0 warnings. Native schematic/PCB agreement: 8 components, 20 physical endpoints, 0 value/footprint/connectivity findings. Structured MPN fields are populated for every schematic component.
- U1 pin mapping checked against Diodes AP3036B DS37004 Rev. 2-2: CTRL=1, VOUT=2, VIN=3, SW=4, GND=5, FB=6.
- R1: 402 ohm +/-1%, direct 0805; calculated nominal output 497.5 microampere, labeled 0.5 mA.
- Routing-only primary: DRC has 0 errors, 0 unconnected items, 1 retained L1 library-footprint mismatch warning. All copper is F.Cu; no vias or back-side tracks.
- Saved routing: 39 segments, 99.5517 mm total, 1 nominal-45-degree segment with 0.0001 mm coordinate-rounding deviation and 0 degree-two right angles.
- Filled with-pour variant: DRC has 0 errors, 0 unconnected items and 1 retained L1 library-footprint mismatch warning.
- Routing-only and with-pour U4, LightBurn and supplier Gerber manufacturing refresh/audit passed. Explicit routing is complete before the front-side GND pour is applied.
- Schematic and board previews visually checked. Current accuracy, startup and open-load recovery require dummy-load measurements.

## Reproduction

```sh
./pcb check --design Ionto_Current_Source/Ionto_Current_Source_Core
./pcb review --design Ionto_Current_Source/Ionto_Current_Source_Core
./pcb verify --design Ionto_Current_Source/Ionto_Current_Source_Core --no-cache
```
