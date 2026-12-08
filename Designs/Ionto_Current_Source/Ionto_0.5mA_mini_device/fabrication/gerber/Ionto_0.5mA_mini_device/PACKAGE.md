# Fabricator Gerber package

Source: `Ionto_0.5mA_mini_device.kicad_pcb`.
Native Gerber X2, absolute millimetre coordinates, with matching Gerber job and Excellon drill data.

## Layer mapping

- `Ionto_0.5mA_mini_device-F_Cu.gbr`: F.Cu.
- `Ionto_0.5mA_mini_device-B_Cu.gbr`: B.Cu.
- `Ionto_0.5mA_mini_device-F_Mask.gbr`: F.Mask.
- `Ionto_0.5mA_mini_device-B_Mask.gbr`: B.Mask.
- `Ionto_0.5mA_mini_device-F_Silkscreen.gbr`: F.Silkscreen.
- `Ionto_0.5mA_mini_device-B_Silkscreen.gbr`: B.Silkscreen.
- `Ionto_0.5mA_mini_device-F_Paste.gbr`: F.Paste.
- `Ionto_0.5mA_mini_device-B_Paste.gbr`: B.Paste.
- `Ionto_0.5mA_mini_device-Edge_Cuts.gbr`: Edge.Cuts.

PTH drill hits: 4; NPTH drill hits: 0.
Both drill files are supplied; an empty file means no holes of that type.
Paste layers support optional stencil manufacture. Empty backside artwork is intentional when unused.

Use the Gerber job for the source stackup/thickness. Confirm finish, copper weight,
material, tolerances and any assembly requirements against the approved order.
This package provides bare-board fabrication data; it does not include an assembly BOM or placement file.
