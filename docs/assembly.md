# Assembly: interfaces and mating points

`Penkesu(angle)` in `penkesu/assembly.py` builds the computer from the mates
below. This page says which part sits on which, by what anchor, and what moves.

## Frame

`Chassis`, `ScreenCase` and `ScreenPanel` share one frame, with the computer
lying **open flat**: X along the hinge, 0 in the middle; Y = 0 the hinge axis,
keyboard at -Y, screen at +Y; Z = 0 the tray floor. Hinge axis at Z = 23.5
(`HINGE_Z`). Put all three at the identity and they are assembled, open flat.
The original STL files keep the screen 0.4 mm further right than the chassis; the
STEP file centres both. Here both are centred, so each lug has the same 0.4 mm side gap.

The covers have their origin on the hinge axis.

## Two rigid groups and one joint

```
Lower (fixed)                      Upper (turns about the hinge axis)
  Chassis                            ScreenCase
    HeatSetInsert x 2                  HeatSetInsert x 4
    MidHingeCover                      ScreenPanel
      PanHeadScrew x 2                   PanHeadScrew x 4
    HingeCartridge x 2                   HDMILCD79 (display)
    KeyboardBoard                      SideHingeCover x 2
      48 ChocSwitch -> 48 Keycap
    Battery
    RaspberryPiZero2W
    PowerBoostBoard
    FrameSlideSwitch
    HDMIFlexAdapter 3552               HDMIFlexAdapter 3550 (in the display)
```

One revolute joint: the `pivot` of the right hinge cartridge in `hinge_right` of
the screen case, axis +X, limited to 0-180. Angle 0 is open flat, 180 is closed.
The left cartridge turns on the same axis.

## Mates

Every part is placed by connecting two typed interfaces. The types come from
CADbuildr foundation and stdlib, except `TapeSeat`, which is in
`penkesu/interfaces.py`.

| Part | Its interface | Sits on | Held by |
|---|---|---|---|
| `HingeCartridge` | `plug` (`ShaftEnd`) | `Chassis` `hinge_left` / `hinge_right` (`Bore`, 6 mm, 5.8 mm deep) | epoxy |
| `ScreenCase` | `hinge_left`, `hinge_right` (`PivotHole`) | `HingeCartridge` `pivot` (`PivotPin`), 0.4 mm from the lug | the hinges |
| `SideHingeCover` | `seat` (`PlaneFace`) | `ScreenCase` `cover_left` (39.4 mm) / `cover_right` (39.6 mm) | glue |
| `MidHingeCover` | `seat` (`PlaneFace`) | `Chassis` `mid_cover_seat` | 2 screws |
| `ScreenPanel` | `seat` (`PlaneFace`) | `ScreenCase` `panel_seat` | 4 screws |
| `HDMILCD79` | `glass` (`PlaneFace`), HDMI socket toward the hinge | `ScreenPanel` `display` | held between ribs, pads and panel |
| `HeatSetInsert` | `seat` (`InsertBody`) | `insert_0..3`, `cover_insert_0..1`, `keyboard_insert_0..1` (`InsertPocket`) | melted in |
| `PanHeadScrew` | `head_seat` (`ScrewHead`) | `screw_<n>` of the panel and the middle cover, `mount_0_0` and `mount_0_4` of the keyboard board (`ScrewHole`) | its insert |
| `KeyboardBoard` | `bottom` (`PlaneFace`) | `Chassis` `keyboard_ledge` (Z = 9.5) | rests on the ledge, or 2 screws |
| `ChocSwitch` | `board` (`PlaneFace`) | `KeyboardBoard` `key_<row>_<column>` | solder |
| `Keycap` | `stem` (`PlaneFace`) | `ChocSwitch` `cap` | pressed on |
| `Battery` | `bottom` (`PlaneFace`) | `Chassis` `battery` (`TapeSeat`), long side along X | tape |
| `RaspberryPiZero2W` | `bottom` (`PlaneFace`) | `Chassis` `computer` (`TapeSeat`), sockets toward the hinge | 0.5 mm of tape, which clears the legs of its HDMI socket |
| `FrameSlideSwitch` | `front` (`PlaneFace`) | `Chassis` `power_switch`, in the opening of the right wall | glue |
| `HDMIFlexAdapter` 3550 | `plug` (`CablePlugFace`) | `HDMILCD79` `port_J-HDMI` | plugged in |
| `HDMIFlexAdapter` 3552 | `plug` (`CablePlugFace`) | `RaspberryPiZero2W` `port_J-HDMI` | plugged in |
| `PowerBoostBoard` | `bottom` (`PlaneFace`) | `Chassis` `power_board` (`TapeSeat`), charging port in the right wall | tape |

Row 0 of the key grid is the front row. The placement of battery, computer and
power board follows the wiring photo in the original's README, which names no
fixing for them.

## Screws and inserts

All screws are M2 x 6, each in an M2 heat-set insert 3 mm long.

| Screws | Go through | Insert in |
|---|---|---|
| 4, `panel_screw` | `ScreenPanel.screw_0..3`, head 1 mm above the panel's underside | `ScreenCase.insert_0..3` |
| 2, `cover_screw` | `MidHingeCover.screw_0..1`, head 3 mm above its foot | `Chassis.cover_insert_0..1` |
| 2, `keyboard_screw`, optional | front corner holes of the keyboard board | `Chassis.keyboard_insert_0..1` |

### Two sets of holes

`Case()` has the holes of the original. They need handwork:

- The pockets for the screw heads are 3.5 mm wide. A standard M2 pan head is
  4.0 mm. Use screws with a smaller head, or open the
  pockets up to 4.2 mm; the two at the rear of the panel then break through its
  edge.
- The two holes under the middle cover are 1.8 mm deep and the insert is 3 mm
  long. Drill them 4 mm deep first; the plastic below is solid.
- The two front holes in the tray are 1 mm further out and 1 mm further forward
  than the holes in the keyboard board, so the board cannot be screwed down. It
  rests on its ledge, as the original allows.

`Case(holes=FITTED)` changes the holes so everything goes in:

| | `Case()` | `Case(holes=FITTED)` |
|---|---|---|
| Pocket for the screw head | 3.5 mm | 4.2 mm |
| Hole for the insert | 3.5 mm | 3.2 mm |
| Insert holes under the middle cover | 1.8 mm deep | 4.0 mm deep |
| Insert holes for the keyboard | 218.0 mm apart, 3.0 mm deep | 216.0 mm apart, 5.0 mm deep, in two small posts |
| Rear screws of the panel | 2.2 mm from the rail | 2.6 mm |
| Screws of the middle cover | 2.3 mm from its ends | 2.6 mm |

The battery sits 4 mm further right there, clear of the new post. The two sets
do not mix: print the tray, the screen case, the panel and the middle cover from
the same one. Neither has been printed.

### Holes left empty

- 13 of the 15 holes in the keyboard board: the tray has nothing under them.
- The mounting holes of the Raspberry Pi and the PowerBoost: the tray has no
  posts, the boards are taped down.
- The mounting holes of the display's driver board: the case holds the display
  by its edges.
- The two front holes in the tray, unless you use `FITTED`.

## Cables

`penkesu/cables.py` wires the computer with a `Harness` from
`cadbuildr-electronics`. Which pad goes to which follows the wiring table of the
original. The routes, the wire sizes, the micro-USB plugs and the switch are
chosen here.

| Cable | From | To | Made of |
|---|---|---|---|
| `RIBBON` | display HDMI, adapter 3550 | Raspberry Pi mini HDMI, adapter 3552 | Adafruit 3561, 20 cm |
| `DISPLAY-POWER` | display `TOUCH` micro-USB | PowerBoost 5V and GND, at its output end | two 28 AWG wires |
| `COMPUTER-POWER` | Raspberry Pi `PWR IN` micro-USB | PowerBoost 5V and G, in its pad row | two 28 AWG wires |
| `BATTERY` | battery | PowerBoost Bat and GND | two 26 AWG wires |
| `SWITCH` | PowerBoost EN and GND | slide switch | two 28 AWG wires |

The ribbon goes up from the display's socket, through the groove of the screen
case (X -16.2 to 13.8) and into the middle barrel. There it is rolled around the
display's power wires and runs along the hinge axis. It drops through the chassis
at X 24.8 to 54.8 under the middle cover and is folded three deep over the
Raspberry Pi's adapter. On the axis both cables only twist: their length is the
same at every hinge angle.

- The display's adapter is 1 mm thick and has to stand in front of the glass, so
  its plug goes 7 mm into the socket. Without the case it could go in further.
- The model rolls the ribbon into a plain tube. The original wraps it twice.
- Two wires in one cable are drawn as one round cable.

## Not in the model

- The diodes on the keyboard board.
- The keyboard's USB cable. It would go from the Pro Micro to the middle
  micro-USB socket of the Raspberry Pi; without the Pro Micro it has no other end.
- The Pro Micro. Its pads on the keyboard board are above the battery. There the
  battery leaves 3.5 mm and the Pro Micro needs 4.4 mm with its USB socket, so it
  does not fit under a 6 mm battery pack. A thinner pack, or a controller on
  wires in the free corner at the front right, solves it.
- A pin header on the Raspberry Pi. The board with its header is taller than the
  9.5 mm under the keyboard.

## Checked on the assembly

`tests/test_assembly.py` measures the solids at eight hinge angles, with every
component of the display, the Raspberry Pi and the PowerBoost:

- nothing overlaps while the lid turns, except the two end discs of the screen
  case. They graze the chassis from 120 degrees on, 0.6 mm3 each when closed.
  The screws and inserts also cut into the tight holes of the original, as above;
- the Raspberry Pi and the PowerBoost stay more than 3 mm under the keyboard
  board, and the charging port stands in the middle of its opening;
- closed, the keycaps end 3.9 mm under the display glass and 1.9 mm under the
  bezel; the switch and cap heights are estimated.

`tests/test_cables.py` checks that every cable ends in a socket or on a pad, that no
bend is too tight, that the lengths hold at every hinge angle and that the ribbon
is not longer than the one sold. The cables take part in the overlap check.

`tests/test_fasteners.py` checks every screw: it has an insert under it, its head
sits on its face, and at least 2.6 mm of its thread is in the insert. With
`FITTED`, no screw touches the plastic or the bottom of its hole. The parts list
counts what the assembly holds.
