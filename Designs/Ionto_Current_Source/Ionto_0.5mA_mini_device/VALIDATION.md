# Validation

## Fabrication snapshot — 2026-12-08

- KiCad CLI 10.0.6 ERC reported zero errors and warnings. Native-export comparison matched 8 components and 20 physical endpoints with zero findings. All schematic components have MPN fields.
- Standard DRC after refilling an isolated copy reported zero errors, zero unconnected items, and four single-layer via warnings. The four Ø0.40 mm via holes require barrel plating. The warnings reflect connectivity in the saved PCB before the separately processed back-side pattern is present.
- The CircuitPro, LightBurn and Gerber packages passed generation and freshness checks. The absolute-coordinate CircuitPro profile has one closed perimeter. Its drill file has four hits and its bottom artwork has four Ø0.80 mm via lands. The separately etched back-side pattern and hydrogel channel require separate process inputs.
- The saved PCB, schematic and KiCad project settings were preserved during export.

## Reproduction

From the repository root:

```sh
./pcb check --design Ionto_Current_Source/Ionto_0.5mA_mini_device
./pcb review --design Ionto_Current_Source/Ionto_0.5mA_mini_device --no-cache
./pcb build --design Ionto_Current_Source/Ionto_0.5mA_mini_device --no-cache
```
