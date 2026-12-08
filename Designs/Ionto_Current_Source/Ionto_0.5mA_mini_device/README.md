# Ionto 0.5 mA Mini Device

This project adapts the [Ionto 0.5 mA Mini](../Ionto_0.5mA_mini/README.md) to a C-shaped board with a hand-drawn front copper zone. Back-side copper and the hydrogel channel are separate process operations. The layout includes the project-local symbol and footprint libraries, pin-level topology, and BOM.

The inherited circuit uses an AP3036BKTR-G1 with a 402-ohm feedback resistor for 0.5 mA nominal output and a protected 1S LiPo input (3.0–4.2 V). J1 is the battery input. J2 carries the output and feedback return. Regulation at the intended current and open-load behavior require dummy-load bench verification.

## Fabrication

- [CircuitPro U4](fabrication/u4/Ionto_0.5mA_mini_device/) provides the front copper, closed board profile, via-land artwork for the back side, and four Ø0.40 mm plated through-holes. Map `DrillPlated.drl` to `DrillPlated` and use a process that includes through-hole plating. The back-side artwork contains the four via lands. The separately etched pattern requires its own process input.
- [LightBurn](fabrication/lightburn/Ionto_0.5mA_mini_device/) provides the front mask DXF.
- [Gerber and Excellon](fabrication/gerber/Ionto_0.5mA_mini_device/) preserve the saved CAD layer and drill classifications. The supplier package specifies four PTH hits and zero NPTH hits.

Open [Ionto_0.5mA_mini_device.kicad_pro](Ionto_0.5mA_mini_device.kicad_pro) in KiCad. See [Validation](VALIDATION.md) for the saved layout checks.
