# AP3036B 0.5 mA Nominal Current Source Core

## Electrical specification

- Input: protected 1S LiPo, intended 3.0-4.2 V operating range.
- U1: Diodes Incorporated AP3036BKTR-G1, SOT26 on KiCad SOT-23-6. Pin mapping: 1 CTRL, 2 VOUT, 3 VIN, 4 SW, 5 GND, 6 FB.
- R1: Yageo RC0805FR-07402RL, 402 ohm +/-1%, 0805 mounted directly on the PCB. Nominal current is 0.2 V / 402 ohm = 497.5 microampere, labeled 0.5 mA nominal.
- C1: 1 microfarad / 10 V X7R 0805; C2: 0.22 microfarad / 50 V X7R 0805; L1: SRN4018-220M, 22 microhenry.
- AP3036B feedback specification: 188-212 mV at the datasheet's 20 mA / four-LED test condition. Combined with a 1% R1, the calculated range is approximately 463-533 microampere; regulation at this design's lower current requires bench measurement.
- Typical overvoltage protection is 30 V. C2 retains its 50 V rating. The rectifier is integrated.

## Interfaces and mechanics

J1, J2 and J3 are 2.54 mm SMT headers. J3 pin 1 is VIN and pin 2 is CTRL. Fit a shunt for always-on operation. With the shunt removed, drive CTRL explicitly. CTRL high must be at least 1.5 V and low no more than 0.4 V. The board is 27 x 20 mm.

J1 pin 1 is BAT+, pin 2 GND. J2 pin 1 is STIM+, pin 2 is the FB/load-return node. The controlled path is VOUT -> external load -> FB -> R1 -> GND.

All components and routing use the front side. Pin-level connectivity is recorded in schematic_topology.json; the native schematic and PCB carry matching component associations. BOM.csv is the assembled-board procurement table (7 unique required MPNs). Check current distributor availability when ordering.

## Verification and outputs

See VALIDATION.md for current saved-file verification. Current regulation, startup, open-load reconnection and fault behavior require dummy-load measurements.

From the repository root:

```sh
./pcb check --design Ionto_Current_Source/Ionto_Current_Source_Core
./pcb review --design Ionto_Current_Source/Ionto_Current_Source_Core
./pcb build --design Ionto_Current_Source/Ionto_Current_Source_Core
```

## Sources

- [Diodes AP3036B datasheet, DS37004 Rev. 2-2](https://www.diodes.com/datasheet/download/AP3036B.pdf)
