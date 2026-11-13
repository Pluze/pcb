# Validation

## Current evidence - 2026-11-12

- ERC: 0 errors, 0 warnings. Native schematic/PCB comparison: 8 components, 20 physical endpoints, 0 value/footprint/connectivity differences; all schematic components have MPN fields.
- R1: 402 ohm, direct 0805; calculated nominal current 497.5 microampere. R2: 0 ohm 0805 VIN-to-CTRL link. U1: AP3036BKTR-G1.
- Board outline: 18.9 x 11.9 mm, 224.91 mm2. All component positions and rotations match the saved manual layout.
- Explicit routing: 43 F.Cu segments, 72.5464 mm total, no vias or back-side tracks. Routing-only DRC: 0 errors, 0 warnings and 0 unconnected items. Silk labels use 0.8 mm text and include the 0.5mA output marking.
- Both JST connectors have two electrical pads; physical mounting tabs extend beyond the PCB.
- Primary board is routing-only; the generated with-pour variant uses the repository hand-assembly profile. Copper clearance, edge inset, thermal gap and thermal spoke width are 0.50 mm; minimum fill thickness is 0.25 mm.
- R1 pad 2 uses explicit GND routing and zone_connect 0.
- Filled with-pour variant: DRC has 0 errors, 0 warnings and 0 unconnected items.
- U4, LightBurn and supplier Gerber outputs regenerated; scoped verification, manufacturing freshness and repository checks passed.
- Routing-only and filled-board previews visually inspected.

## Reproduction

```sh
./pcb check --design Ionto_Current_Source/Ionto_0.5mA_mini
./pcb review --design Ionto_Current_Source/Ionto_0.5mA_mini
./pcb build --design Ionto_Current_Source/Ionto_0.5mA_mini
./pcb verify --design Ionto_Current_Source/Ionto_0.5mA_mini --no-cache
```
