# Systemair SAVE RS-485 board

> [!WARNING]
> This hardware is untested. Rev A has not been built or tried on a real unit yet. Check the design before you order
> or connect it to your ventilation unit.

A small interface board between a Seeed Studio XIAO ESP32 (C3, C6 or S3) and the RS-485 ports of a
Systemair SAVE ventilation unit, powered from the unit's own 24 V. Made for the
[esphome-systemair](https://github.com/francisrath/esphome-systemair) component. Tested target: SAVE VSR 500.

![board](docs/render-3d.png)

## Connecting

Use **either** the RJ sockets **or** the screw terminal, never both.

- **Panel bus** (where the control panel and SAVE CONNECT plug in): put the board in the panel cable with
  J1 and J2. They are wired 1:1, so the board passes the bus through to the panel.
- **External Modbus port**: wire J3 to the Modbus A/B terminals and the 24V/GND terminals on the
  connection board.

| RJ22 (4P4C) pin | Panel cable wire | Signal |
|---|---|---|
| 1 | black | GND |
| 2 | red | +24 V |
| 3 | green | RS-485 B |
| 4 | yellow | RS-485 A |

Pin 1 is the leftmost contact with the plug's contacts facing you, clip at the back, cable pointing down.
The Systemair panel cable is straight (1:1).

J3 (3.5 mm screw terminal): A, B, 0V, 24V, as printed on the board.

## Firmware pins

| Signal | XIAO pin | ESP32-C3 | ESP32-C6 | ESP32-S3 |
|---|---|---|---|---|
| TX (to transceiver DI) | D3 | GPIO5 | GPIO21 | GPIO4 |
| DE/RE | D4 | GPIO6 | GPIO22 | GPIO5 |
| RX (from transceiver RO) | D5 | GPIO7 | GPIO23 | GPIO6 |
| Status LED (WS2812B, optional) | D10 | GPIO10 | GPIO18 | GPIO9 |

```yaml
uart:
  id: uart_bus
  tx_pin: GPIO5
  rx_pin: GPIO7
  baud_rate: 115200

systemair:
  uart_id: uart_bus
  flow_control_pin: GPIO6

light:                     # optional status LED (D3)
  - platform: esp32_rmt_led_strip
    rgb_order: GRB
    pin: GPIO10
    num_leds: 1
    chipset: WS2812
    name: Status LED
```

(ESP32-C3 pin numbers shown.)

## Circuit

- 24 V input: 200 mA resettable fuse, reverse-polarity Schottky, SMAJ28A TVS, 47 µF bulk.
- AP63200 buck, 24 V to 3.3 V (set by R3/R4; PFM keeps it efficient at light load). L1 has extended pads for hand
  soldering. It feeds the XIAO's 3V3 pin and the transceiver directly; the XIAO's 5V pin is
  left open, so the module's own diode keeps a connected USB host from being back-fed.
- THVD2410 RS-485 transceiver. A/B survive ±70 V DC (a 24 V wiring mistake) and have ±12 kV IEC ESD protection.
  DE/RE are held low during boot (receive only).
- Termination: 120 Ω, enabled by bridging the TERM solder jumper. Only do this at a bus end. Bias resistors
  R6/R7 are not fitted by default. Neither the termination nor the bias resistors survive 24 V on A/B.
- Optional WS2812B status LED (D3, with C9) on D10. Leave both off if you don't want it. It runs from 3.3 V, below
  its 3.5 V minimum: it works, but blue and white come out dimmer.
- Test points: VIN, 3V3, GND, A, B, TX, DE, RX.
- Two M2.5 mounting holes.

The unit's 24 V output is rated 200 mA in total, shared with the control panel and SAVE CONNECT. This board
draws about 20 mA on average and up to about 65 mA during Wi-Fi bursts. The optional LED adds up to about
40 mA at full white (on the 3.3 V side, so less from the 24 V).

## Ordering

`production/` holds the Gerber zip, the BOM and the pick-and-place file in JLCPCB's format.
U3 (the XIAO) is not in the BOM. Solder it on with header pins or by its castellated edge.
Every BOM part is an LCSC stock part, so the board can also be ordered bare and hand-assembled.

## Housing

`enclosure/` has a two-part 3D-printed housing (lid and base) held by two LCSC tapping screws. See
[enclosure/README.md](enclosure/README.md).

## Files

- `systemair-rs485.kicad_pro`: KiCad 10 project. Schematic PDF in `docs/`.
- The XIAO footprint (`systemair-rs485.pretty/XIAO_DIP.kicad_mod`) comes from Seeed Studio's
  [OPL KiCad library](https://github.com/Seeed-Studio/OPL_Kicad_Library) (CC BY-SA 4.0).
- `systemair-rs485.3dshapes/`: simplified 3D models for parts KiCad has none for, kept small (outside shape only).
  The XIAO is rebuilt to the dimensions of the
  [XIAO ESP32-C3 model on GrabCAD](https://grabcad.com/library/seeed-studio-xiao-esp32-c3-1) that Seeed links to;
  `.wrl` (with the shield label) is used for renders, `.step` for mechanical export. The RJ jack follows the
  LXWCONN 55A-1X1-4P4C drawing, the 1812 fuse the LCSC part dimensions.

Not affiliated with Systemair.
