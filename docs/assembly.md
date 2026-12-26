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
    MidHingeCover                      HDMILCD79 (display)
    KeyboardBoard                      ScreenPanel
      48 ChocSwitch -> 48 Keycap       4 HeatSetInsert
    Battery                            SideHingeCover x 2
    RaspberryPiZero2W                  HingeCartridge x 2 (body)
    PowerBoostBoard
```

One revolute joint: `Chassis.hinge` to `ScreenCase.hinge`, axis +X, limited to 0-180.
Angle 0 is open flat, 180 is closed.

## Mates

| Moving part | Its anchor | Sits on | Fixed by |
|---|---|---|---|
| `ScreenCase` | `hinge_left`, `hinge_right` | `Chassis` `hinge_left`, `hinge_right`, 0.4 mm apart along X | hinge cartridges |
| `HeatSetInsert` | `seat` | `ScreenCase` `insert_0..3` | melted in |
| `HingeCartridge` | `plug`, plug pointing inward | `Chassis` `hinge_left` / `hinge_right`, bore 6 mm, 5.8 mm deep | epoxy |
| `SideHingeCover` | `seat` | `ScreenCase` `cover_left` (39.4 mm) / `cover_right` (39.6 mm) | glue |
| `MidHingeCover` | `seat` | `Chassis` `mid_cover_seat` | 2 x M2x6 into `cover_insert_0/1` |
| `ScreenPanel` | `origin` | `ScreenCase` `origin` | 4 x M2x6 into `insert_0..3` |
| `HDMILCD79` | `glass` | `ScreenPanel` `display`, HDMI socket toward the hinge | held between ribs, pads and panel |
| `KeyboardBoard` | `bottom` | `Chassis` `keyboard_ledge` (Z = 9.5) | rests on the ledge |
| `ChocSwitch` | `board` | `KeyboardBoard` `key_<row>_<column>` | soldered |
| `Keycap` | `stem` | `ChocSwitch` `cap` | pressed on |
| `Battery` | `bottom` | `Chassis` `battery`, long side along X | tape |
| `RaspberryPiZero2W` | `bottom` | `Chassis` `computer`, turned 180 degrees: sockets toward the hinge | 0.5 mm of tape, which clears the legs of its HDMI socket |
| `PowerBoostBoard` | `bottom` | `Chassis` `power_board`, turned 180 degrees: charging port in the right wall | tape |

Row 0 of the key grid is the front row. The placement of battery, computer and
power board follows the wiring photo in the original's README.

## Screws

| Screws | Head seat | Insert |
|---|---|---|
| 4 x M2x6, group `panel` | `ScreenPanel.screw_0..3`, 1 mm above the panel's underside | `ScreenCase.insert_0..3`, 3.5 mm hole from Z = 20 |
| 2 x M2x6, group `mid_cover` | `MidHingeCover.screw_0..1`, 3 mm above its foot | `Chassis.cover_insert_0..1`, 3.5 mm hole, **1.8 mm deep** |
| 2 x M2x6, optional | keyboard board corner holes | `Chassis.keyboard_insert_0..1`, 3.5 mm hole, 3 mm deep |

The middle cover's holes are shallower than any M2 insert, so an insert there
stands in a deeper hole than the files show. The keyboard's corner holes are
216.0 mm apart and the inserts 218.0 mm, so each screw sits about 1 mm off.

## Cable

The display cable leaves the display's HDMI socket near the hinge, runs in the
groove of the screen case (X -16.2 to 13.8), turns inside the middle barrel and
drops through the chassis at X 24.8 to 54.8 under the middle cover. The two
passages are 41 mm apart along the hinge: the cable runs along the barrel, where
the original wraps it twice.

## Not in the model

- The display cable and its two adapters, the power switch and the diodes.
- The Pro Micro. Its pads on the keyboard board are above the battery. There the
  battery leaves 3.5 mm and the Pro Micro needs 4.4 mm with its USB socket, so it
  does not fit under a 6 mm battery pack. A thinner pack, or a controller on
  wires in the free corner at the front right, solves it.
- The two inserts under the middle cover: their holes are 1.8 mm deep and an M2
  insert is 3 mm long.
- A pin header on the Raspberry Pi. The board with its header is taller than the
  9.5 mm under the keyboard.

## Checked on the assembly

`tests/test_assembly.py` measures the solids at eight hinge angles, with every
component of the display, the Raspberry Pi and the PowerBoost:

- nothing overlaps while the lid turns, except the two end discs of the screen
  case. They graze the chassis from 120 degrees on, 0.6 mm3 each when closed;
- the Raspberry Pi and the PowerBoost stay more than 3 mm under the keyboard
  board, and the charging port stands in the middle of its opening;
- closed, the keycaps end 3.9 mm under the display glass and 1.9 mm under the
  bezel; the switch and cap heights are estimated;
- the screws: a standard M2 pan head is 4.0 mm wide and the pockets are
  3.5 mm, so it needs a smaller head or a wider pocket. Under the
  middle cover, a 6 mm screw reaches 1.2 mm past the bottom of its hole.
