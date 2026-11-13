# CircuitPro RP 1.x / ProtoLaser U4 Manufacturing Input

Read this reference when preparing or diagnosing KiCad manufacturing inputs for an LPKF ProtoLaser U4 running CircuitPro RP 1.x.

## Separate parser format from manufacturing target

CircuitPro's import screen makes two independent decisions for every selected file:

1. `Format` chooses the parser used to decode the file.
2. `Target` assigns the decoded geometry to a manufacturing layer or operation.

A file can preview at the correct size while still be unusable by the workflow if its target remains a filename-named user layer. Set both fields explicitly.

| KiCad content | File extension | CircuitPro `Format` | CircuitPro `Target` |
| --- | --- | --- | --- |
| Front copper | `.gtl` | `GerberX` | `TopLayer` |
| Back copper | `.gbl` | `GerberX` | `BottomLayer` |
| Finished outer perimeter | `.gm1` | `GerberX` | `BoardOutline` |
| Repeated coupon/depanel contours inside one processing perimeter | `.gm2` | `GerberX` | `CutInside` |
| Electrical through-hole or via drill | `.drl` | `Excellon` | `DrillPlated` |
| Mechanical-only non-plated drill | `.drl` | `Excellon` | `DrillUnplated` |

Do not leave `Target` on an imported filename; that creates an unclassified user layer even when the geometry preview looks correct. `BoardOutline` is the single outer processing/containment perimeter. `CutInside` is for deliberate contours inside that perimeter, including repeated coupon/depanel contours; it is not the target for a single board's finished outer perimeter. Do not manually mirror back copper; the double-sided CircuitPro workflow owns the material turn and registration transform.

For a multi-coupon panel, do not assign several disjoint coupon perimeters to `BoardOutline`. CircuitPro RP 1.x uses that layer as the containment boundary for top/bottom structuring; disjoint finished-board rectangles can make valid copper appear outside the interpreted outline and suppress its toolpaths. Export one continuous processing perimeter as `BoardOutline`, export all coupon contours in a second Gerber mapped to `CutInside`, and generate those cuts only after drilling and both copper sides are complete. Operator evidence from CircuitPro RP 1.0 Advanced confirms that `BoardOutline` and `CutInside` are separate installed targets.

If `Structure Top` or `Structure Bottom` reports objects outside the board outline, check the import contract before changing copper Gerbers:

1. prove that exactly one continuous closed contour is mapped to `BoardOutline`;
2. prove that all coupon/depanel contours are in the separate file mapped to `CutInside`;
3. confirm the copper extents are contained by the `BoardOutline` centerline;
4. discard the current import and re-import the corrected package so stale layer assignments cannot survive;
5. if the installed workflow still interprets `CutInside` as excluded structure area, disable or defer that layer while computing top/bottom structure, then enable it only for the final cutting phase.

## Format selection

Use RS-274X `GerberX` with embedded apertures for copper/profile, and decimal Excellon for drills. CircuitPro RP 1.x input uses the compatibility switches below. Select a format and target for each imported layer.

## KiCad export contract

Before using a helper or CLI fallback, load the current Konnect `pcb_export` and `manufacturing` schemas. Use native guarded export tools when they expose every required option. The currently verified manufacturing-package tool targets board houses, and the current `export_gerber` surface does not expose the RP 1.x compatibility switches; for that proven gap, use KiCad CLI.

Gerber requirements:

- export only the copper sides actually used plus `Edge.Cuts`; for a multi-coupon panel, also export the dedicated coupon-cut user layer as a separate Gerber;
- retain Protel extensions;
- disable X2 attributes with `--no-x2`;
- disable netlist attributes with `--no-netlist`;
- keep one absolute coordinate system shared with the drill output.

Excellon requirements:

- millimetres;
- absolute origin;
- explicit decimal coordinates;
- Y mirroring disabled;
- full header, not minimal header;
- PTH and NPTH separated;
- normal routed representation for oval holes unless the installed process requires otherwise.

In decimal mode, a displayed drill-artwork size such as `1 x 1 mm` is the geometric extent of one 1 mm hole. It is not evidence of a `1:1` integer/fraction coordinate format; KiCad's precision control is not used to reinterpret explicit decimal coordinates.

## Filename and directory contract

Use a separate machine-input directory for each independently imported board or variant. The directory name identifies the design or variant, so filenames inside it can remain short, ASCII-only, and role-based.

Run the project manufacturing controller rather than exporting a primary board directly. The primary PCB is the routing-only source and default package. Unless the design carries an explicit no-pour exception, the controller derives a with-pour production variant from the repository layout profile, refills and DRCs it in temporary staging, and exports both packages. Validate the primary board first and stop on any unconnected item before evaluating the pour. Compare laser-processing time in CircuitPro using the selected copper-removal strategy and material recipe.

For the verified CircuitPro RP 1.0 workflow, make each basename identical to its target so the operator can audit the import row without translating names:

- `TopLayer.gtl`
- `BottomLayer.gbl`
- `BoardOutline.gm1`
- `CutInside.gm2` only when deliberate internal or coupon/depanel contours exist
- `DrillPlated.drl` for non-empty electrical drill data
- `DrillUnplated.drl` only for non-empty mechanical drill data

Do not encode a current tool diameter into the drill filename. A role name remains true when another drill diameter is added later.

The extensions are the conventional Protel/KiCad role hints; the basename is for operator clarity. Never depend on the filename alone for manufacturing behavior: verify the CircuitPro `Target` explicitly.

The directory selected for import must contain only actual machine inputs. Exclude ZIP archives, Gerber job files, empty drill files, documentation, maps, reports, logs, and earlier export attempts. CircuitPro RP 1.x may try to classify every selected file and report failures for harmless metadata or empty outputs.

## PTH meaning in a no-THP process

Classify holes by electrical design intent, not by whether this fabrication run plates the barrel. A CAD via that will be manually solder-filled between front and back copper remains logical PTH data and maps to `DrillPlated`. Selecting a `U4_DoubleSided_NoTHP` workflow suppresses the plating process; it does not turn the connection into a mechanical NPTH. Document the manual solder operation and require a front-to-back continuity test.

## Delivery validation

Run `tools/pcbflow/kicad/scripts/export_circuitpro_u4_packages.py audit DESIGN_DIR` or `export DESIGN_DIR --force`. Do not duplicate PCB facts in a package manifest. The shared discovery helper reads each `.kicad_pcb`, derives used copper and mask sides, detects the semantic `Coupon.Cuts` user layer, and independently counts source drill hits and closed coupon contours. Repository convention exports panel files when present; otherwise it exports the matching routing-only primary PCB plus any generated production variants. The exporter refills only an isolated staging copy before DRC and plotting, so neither the primary source nor the generated unfilled zone definition is mutated. It owns KiCad CLI arguments, target-aligned filenames, empty-drill omission, package replacement, and source-freshness comparison. Its validator counts connected Gerber contours rather than raw pen-up commands and compares exported drill/contour counts with the PCB-derived expectations.

Before delivery:

1. preserve any previous delivered package in a recoverable operating-system temporary backup;
2. prove the source board is the intended saved revision and run the appropriate DRC;
3. confirm each import directory contains only intended, non-empty machine inputs;
4. reject Gerbers containing X2 object/net attributes such as `TO,N,...`;
5. confirm each drill file contains at least one tool and coordinate;
6. confirm copper, drill hits, and profile use the same absolute origin and intended overlay;
7. for a panel, confirm the board-outline Gerber contains exactly one closed contour and the cut-inside Gerber contains the expected number of coupon contours;
8. record the expected displayed extents, noting that profile display bounds may include the Gerber drawing aperture while the cut follows its centerline;
9. in CircuitPro, verify every `Format` and `Target`, preview the overlay, add the workflow's registration features outside the finished profile, and process both copper sides before cutting the profile.

The exporter refuses to replace an existing package without `--force`, preserves the previous package in an operating-system temporary backup, and never infers PTH/NPTH from the no-THP workflow name.
