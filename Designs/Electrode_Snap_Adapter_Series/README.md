# Electrode Snap Adapter Series

This design family adapts circular thin-film electrodes to an exposed front copper pad intended for soldering a snap connector. Each board has one centered contact on each side and one centered drilled hole. The front contact is fixed at 8 mm; the back contact follows the thin-film electrode diameter.

The boards use the LPKF U4 process with a manually soldered center interconnect. Wick solder through the 1.0 mm drill to join front and back copper, then verify continuity before attaching the film electrode.

## Series

| Variant file | Front snap pad | Back film-electrode pad | Square board | Limiting copper-to-edge margin |
| --- | ---: | ---: | ---: | ---: |
| `Circular_Contact_F8_B5_S10.kicad_pcb` | 8 mm | 5 mm | 10 mm | 1 mm |
| `Circular_Contact_F8_B10_S18p75.kicad_pcb` | 8 mm | 10 mm | 18.75 mm | 4.375 mm |
| `Circular_Contact_F8_B15_S25.kicad_pcb` | 8 mm | 15 mm | 25 mm | 5 mm |
| `Circular_Contact_F8_B20_S30.kicad_pcb` | 8 mm | 20 mm | 30 mm | 5 mm |

| Variant | Front | Back |
| --- | --- | --- |
| 8/5/10 | ![8 mm front pad on 10 mm board](assets/f8-b5-s10-front.png) | ![5 mm back pad on 10 mm board](assets/f8-b5-s10-back.png) |
| 8/10/18.75 | ![8 mm front pad on 18.75 mm board](assets/f8-b10-s18p75-front.png) | ![10 mm back pad on 18.75 mm board](assets/f8-b10-s18p75-back.png) |
| 8/15/25 | ![8 mm front pad on 25 mm board](assets/f8-b15-s25-front.png) | ![15 mm back pad on 25 mm board](assets/f8-b15-s25-back.png) |
| 8/20/30 | ![8 mm front pad on 30 mm board](assets/f8-b20-s30-front.png) | ![20 mm back pad on 30 mm board](assets/f8-b20-s30-back.png) |

Source: `electrode-size-test.dxf`. The 5 mm electrode uses a 10 mm board; other contact/board dimensions follow the table.

## Geometry and fabrication contract

- Substrate: double-sided copper-clad board suitable for the available LPKF U4 process.
- Front: centered 8 mm exposed copper on `F.Cu/F.Mask`, with no paste aperture.
- Back: centered 5, 10, 15, or 20 mm exposed copper on `B.Cu/B.Mask`, with no paste aperture.
- Center interconnect: 2.0 mm copper diameter, 1.0 mm drilled hole, represented as the `CONTACT` via in KiCad.
- Physical interconnect: solder-wicked center hole with front-to-back continuity testing.
- Outline: centered square from the table; no board side is less than 10 mm.
- Contact regions: exposed copper, with silkscreen excluded.
- Finish: bare copper or the finish available in the in-house process; clean and prepare the copper appropriately for the selected film-electrode attachment method.

The base project PCB is the 8/20/30 mm member. Four family members are under `variants/`. The single-net adapter is defined directly by PCB geometry.

## 150 x 100 mm material-efficient panel

[`panels/Snap_Adapter_17up_150x100.kicad_pcb`](panels/Snap_Adapter_17up_150x100.kicad_pcb) places 17 adapters on one 150 x 100 mm raw FR4 sheet while retaining at least three copies of every family member. Finished outlines are separated by 2 mm:

- first row: four 30 mm boards;
- second row: four 25 mm boards and one 18.75 mm board;
- third row: four 18.75 mm boards and four 10 mm boards.

This yields four 30 mm, four 25 mm, five 18.75 mm, and four 10 mm boards. The finished-board area is 8,257.8125 mm², or 55.05% of the raw material area. The 17 coupon-cut contours occupy a 129 x 77.75 mm bounding box. A single 130.5 x 79.25 mm processing boundary surrounds them with a 0.75 mm rail and is the only geometry on `Edge.Cuts`. CircuitPro's documented automatic-fiducial example uses 1.5 mm fiducials whose centers are 4 mm outside `BoardOutline`, so the corresponding outside envelope is 140 x 88.75 mm. Centering leaves 5 mm horizontally and 5.625 mm vertically from the fiducial outer edges to the material edges.

The dashed 150 x 100 mm stock outline and four expected fiducial circles are reference geometry on `Dwgs.User`. The seventeen finished coupon contours are on `User.1` (`Coupon.Cuts`) so they can be imported separately from the continuous `BoardOutline`. Import the five panel machine files, then let CircuitPro create the actual fiducials from `BoardOutline` at 4 mm distance. Use the manufacturing layer mapping below.

| Front | Back |
| --- | --- |
| ![Seventeen-adapter panel, front](assets/panel-17up-150x100-front.png) | ![Seventeen-adapter panel, back](assets/panel-17up-150x100-back.png) |

The previews show the seventeen finished coupons after separation.

## LPKF ProtoLaser U4 fabrication files

The active build target is the 17-coupon panel under
[`fabrication/u4/Snap_Adapter_17up_150x100/`](fabrication/u4/Snap_Adapter_17up_150x100/).
Import its five machine files together: `TopLayer.gtl` → TopLayer,
`BottomLayer.gbl` → BottomLayer, `BoardOutline.gm1` → BoardOutline,
`CutInside.gm2` → CutInside, and `DrillPlated.drl` → DrillPlated. Keep the continuous
processing outline separate from the 17 coupon contours. Use the qualified U4
recipe for complete copper removal and double-sided registration, then perform
the non-plated center-hole solder operation described above. Standalone coupon
sources are under `variants/`; the build publishes the panel as the active target.

## LightBurn solder-mask templates

[`fabrication/lightburn/`](fabrication/lightburn/) contains millimetre DXF files generated from `F.Mask` or `B.Mask` together with `Edge.Cuts`. Import the DXF for the required side into LightBurn. Front files are top-view geometry; back files remain in KiCad board coordinates, so apply LightBurn's horizontal flip only when the chosen tape-transfer orientation requires it. Set laser parameters in the selected LightBurn process profile.

## Regenerate the complete family

From the repository root:

```sh
python3 tools/pcbflow/routing/scripts/generate_circular_contact_board.py \
  --csv Designs/Electrode_Snap_Adapter_Series/series.csv \
  --output-dir Designs/Electrode_Snap_Adapter_Series/variants \
  --via-diameter 2 \
  --via-drill 1 \
  --force
```

Regenerate the base project board:

```sh
python3 tools/pcbflow/routing/scripts/generate_circular_contact_board.py \
  8 20 30 \
  --output-dir Designs/Electrode_Snap_Adapter_Series \
  --name Electrode_Snap_Adapter_Series \
  --via-diameter 2 \
  --via-drill 1 \
  --force
```

Regenerate the 17-adapter panel:

```sh
python3 tools/pcbflow/routing/scripts/generate_circular_contact_panel.py \
  --csv Designs/Electrode_Snap_Adapter_Series/series.csv \
  --output Designs/Electrode_Snap_Adapter_Series/panels/Snap_Adapter_17up_150x100.kicad_pcb \
  --count-each 3 --gap 2 \
  --stock-width 150 --stock-height 100 \
  --fiducial-distance 4 --fiducial-diameter 1.5 --stock-edge-margin 5 \
  --processing-rail 0.75 \
  --row 30:4 \
  --row 25:4,18.75:1 \
  --row 18.75:4,10:4 \
  --via-diameter 2 --via-drill 1 \
  --force
```

Regenerate or audit the U4 and LightBurn manufacturing outputs directly from the KiCad PCB files:

```sh
python3 tools/pcbflow/kicad/scripts/export_circuitpro_u4_packages.py \
  export Designs/Electrode_Snap_Adapter_Series --force
python3 tools/pcbflow/kicad/scripts/export_kapton_lightburn_templates.py \
  export Designs/Electrode_Snap_Adapter_Series --force
```

For another size, the only required geometry inputs remain `FRONT_DIAMETER BACK_DIAMETER BOARD_SIDE`. Keep the front value at 8 mm for this snap-connector family unless the connector changes.

## Assembly

1. Mill both copper patterns, drill the 1.0 mm center hole, and cut the square outline.
2. Deburr and clean both copper surfaces without removing the narrow edge margin on the 10 mm board.
3. Wick solder through the center hole until it wets both copper sides; avoid a large solder mound on the back where the film must sit flat.
4. Measure low resistance between the front and back pads before attaching the film electrode.
5. Attach the thin-film electrode concentrically to the matching back pad and solder the snap connector to the 8 mm front pad.

The 10 mm board has 1 mm copper-to-edge margin around the 8 mm front pad.

## Supplier Gerbers and unified build

`./pcb build --design Electrode_Snap_Adapter_Series` refreshes U4, LightBurn DXF and
[`fabrication/gerber/`](fabrication/gerber/) together. Each supplier package includes
all declared layers, the native Gerber job, PTH/NPTH drill files and `PACKAGE.md`
with layer mapping and order parameters to confirm. For the complete saved-design
routing workflow, use the repository [tool guide](../../tools/pcbflow/README.md).
