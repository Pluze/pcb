# Routing width and copper clearance

Use `repository-defaults.json` for the active U4 hand-assembly profile. Qualify process settings on the intended substrate and equipment.

| Setting | Repository recommendation | Interpretation |
| --- | --- | --- |
| Selectable trace range | 0.1524–0.508 mm, about 6–20 mil | Includes familiar metric 0.25, 0.30, 0.40 and 0.50 mm choices |
| Ordinary trace | 0.25 mm / 9.84 mil | Normal routing choice; existing valid wider tracks need not be changed |
| Controlled low-current path | 0.30 mm / 11.81 mil | Recheck noise, leakage, feedback geometry and actual current |
| Power/switching starting target | 0.50 mm / 19.69 mil | Size from RMS/peak current, copper weight, length and temperature; may exceed 20 mil |
| Minimum track | 0.1524 mm / 6 mil | Only use after confirming copper/process capability; not used by current Ionto or LM555 routes |
| Other-net routing clearance | 0.20 mm / 7.87 mil | Low-voltage starting value; voltage, contamination and process can require more |
| U4 hand-assembly pour clearance | 0.50 mm / 19.69 mil | Assembly moat, distinct from ordinary routing clearance |
| Pour edge inset | 0.50 mm | Must also meet actual board-edge fabrication clearance |
| Thermal gap / spoke | 0.50 / 0.50 mm | Review small-pad connectivity and solderability after refill |
| Minimum pour feature | 0.25 mm | Inspect slivers/islands and qualify physical yield |

Use ordinary and functional routing targets from the profile. Size power paths from their electrical requirements, verify explicit return connectivity, and inspect saved geometry against project DRC rules.

## Process references

- [PCBWay manufacturing tolerances](https://www.pcbway.com/pcb_prototype/PCB_Manufacturing_tolerances.html)
  lists 4 mil manufacturing minima and recommends above roughly 6 mil for economy.
- [JLCPCB copper-weight guidance](https://jlcpcb.com/help/article/jlcpcb-copper-weight)
  shows copper-dependent limits; its 2 oz guidance is around 0.16 mm / 6.5 mil.
  Select minima for the intended copper weight.
- [LPKF U4 brochure](https://www.lpkf.com/fileadmin/mediafiles/user_upload/products/pdf/DQ/brochure_lpkf_protolaser_u4_en.pdf)
  specifies 50/20 µm line/space on FR4 with 18 µm copper. The repository uses a 0.50 mm moat for hand assembly.

Compare laser-processing time in CircuitPro using the selected material recipe. Qualify laser and mechanical-milling parameters separately.

For conventional masked outsourced boards, a smaller pour clearance may be suitable
when it satisfies the chosen manufacturer's rules and the electrical requirements.
Keep board-house settings in the applicable project/process configuration. After a change, refill, run DRC, inspect pad-scale copper and regenerate affected manufacturing packages.
