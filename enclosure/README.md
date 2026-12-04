# Housing

> [!WARNING]
> Untested, like the board. Print one and check the fit before printing more.

A two-part 3D-printed housing, 52.6 × 56.5 × 17.5 mm.

![exploded](housing-exploded.png)

| | |
|---|---|
| ![front](housing-front.png) | ![back](housing-back.png) |

- **Lid** (`systemair-rs485-lid.stl`): covers the board. One opening at the front takes the terminal and both RJ
  sockets: the sockets stick up through the lid, and the terminal is open for wires, a screwdriver and its
  A / B / 0V / 24V labels. The XIAO's USB-C has a window at the back. Two studs land on the board around the mounting
  holes.
- **Base** (`systemair-rs485-base.stl`): a plate that drops inside the lid walls, with bosses under the mounting holes
  and counterbores for the screw heads underneath.

The lid has no window for the optional status LED: print the lid in a translucent filament if you want to see it.

## Printing

The STL files are ready to slice: oriented for printing, centred, on the bed. The lid is upside down (ceiling on the
bed) and the base flat side down. Neither needs supports. PETG or PLA, 0.2 mm layers, 3 or more walls so the studs
and bosses are solid. The STEP files are in the board's coordinates, for checking the fit in a CAD tool.

## Screws

Two pan head tapping screws, from below through the base and the board into the lid studs:

| Screw | LCSC | Thread in the stud |
|---|---|---|
| PB2.6×10, flat point (preferred) | [C357491](https://www.lcsc.com/product-detail/C357491.html) | about 6 mm |
| BA2.6×8, 5 mm head (alternative) | [C5333863](https://www.lcsc.com/product-detail/C5333863.html) | about 4 mm |

The studs have 2.2 mm pilot holes, so the screws cut their own thread.

## Assembly

1. The base plate sits 3.5 mm under the board. The terminal pins (2.9 mm) and RJ socket pins (1.6 mm) fit as they
   are. If the XIAO is on header pins, put the short ends through the board, or trim the pins to under 3 mm.
2. Put the board into the upturned lid, with the sockets in their windows.
3. Lay the base in, bosses down onto the board, and drive the two screws. Stop when they're snug, so the plastic
   thread doesn't strip.

## Editing

`housing.py` builds both parts from the board's dimensions with OpenCascade (`pip install cadquery-ocp`):

```
python housing.py
```

The parts use the board's KiCad coordinates, so they line up with a STEP export of the board
(`kicad-cli pcb export step --subst-models systemair-rs485.kicad_pcb`). Clearances, wall thickness and the stud and
screw sizes are at the top of the script.
