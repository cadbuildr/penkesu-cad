# Penkesu Computer

Parametric Python CAD of the **Penkesu Computer**, the retro handheld with a
7.9 inch widescreen and a 48-key keyboard designed by
[Penk Chen](https://github.com/penk/penkesu). Six printed parts, around the
makers' display and boards. The size of the case follows the display and the
keyboard you give it.

![The assembled computer, open](preview.png)

[Project page](https://cadbuildr--penkesu.cadbuildr.io/) ·
[Turn it around in 3D](https://hub.cadbuildr.com/projects/cadbuildr/penkesu) ·
[Original project](https://github.com/penk/penkesu)

## Install

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/cadbuildr/penkesu-cad && cd penkesu-cad
uv sync
uv run pytest
```

## Usage

```python
from cadbuildr.foundation import show
from penkesu import CLOSED, FITTED, Case, Display, Penkesu, ScreenCase

show(Penkesu())           # the assembled computer, open as in use
show(Penkesu(CLOSED))     # any hinge angle from 0 (flat) to 180 (closed)

# another display: give its outline, lit area and depth
wide = Case(display=Display(width=230, height=75, active_width=213, active_height=60.4))
show(ScreenCase(wide))    # Chassis(wide) and ScreenPanel(wide) match it

# holes that take standard M2 screws and inserts, also for the keyboard
show(Penkesu(case=Case(holes=FITTED)))
```

The default case has the original's screw holes. Three things need handwork
there: the pockets for the screw heads are too narrow for a standard M2 screw,
the insert holes under the middle hinge cover are too shallow, and the two front
holes in the tray miss the keyboard board's holes. `FITTED` corrects all three.

`Penkesu(cables=False)` leaves the wiring out. The connections are those of the
original guide. The routes, the wire sizes and the switch are chosen here.

The hinge side keeps its size when the case grows. The pads and the plug relief
behind the display follow the 7.9 inch module's driver board: check them
against the back of another display.

## Parts

| Printed part | Class |
|---|---|
| Chassis | `Chassis` |
| Screen case | `ScreenCase` |
| Screen panel | `ScreenPanel` |
| Hinge cover, left | `SideHingeCover(length=39.4)` |
| Hinge cover, right | `SideHingeCover` |
| Hinge cover, middle | `MidHingeCover` |

The dimensions follow commit `6f41aca` of the original.

Where the model is simpler than the original: the inside corners of the
chassis' lower bay and the rounded rims of the hinge barrels.

The bought parts come from CADbuildr vendor libraries where one exists:

| Bought part | Class | Library |
|---|---|---|
| Waveshare 7.9inch HDMI LCD | `HDMILCD79` | `cadbuildr-vendor-waveshare` |
| Raspberry Pi Zero 2 W | `RaspberryPiZero2W` | `cadbuildr-vendor-raspberrypi` |
| Adafruit PowerBoost 1000C | `PowerBoostBoard` | `cadbuildr-vendor-adafruit` |
| Adafruit HDMI adapters 3550 and 3552, ribbon cable 3561 | `HDMIFlexAdapter`, `flex_cable()` | `cadbuildr-vendor-adafruit` |
| Slide switch, wires, micro-USB plugs | `FrameSlideSwitch`, `Harness` | `cadbuildr-electronics` |
| Pro Micro | `ProMicro` | `cadbuildr-vendor-sparkfun` |
| Screws (6, or 8) and heat-set inserts (6, or 8), M2 | `PanHeadScrew`, `HeatSetInsert` | `cadbuildr-stdlib` |

The Pro Micro, the keyboard's controller, is in the parts list but not in the
assembled model: it does not fit in the space the drawings leave for it, so its
USB cable is left out too.

Battery, hinges, keyboard board, switches and keycaps are simple shapes in
`penkesu/bought.py`.
[bom/bom.csv](bom/bom.csv) says which sizes are published and which are
estimated. [docs/assembly.md](docs/assembly.md) lists how the parts are mated,
what holds each one, what is left out of the assembly and what was checked on it.

## Credits and licence

The Penkesu Computer is designed by Penk Chen
([penk/penkesu](https://github.com/penk/penkesu), MIT). This is an independent
remake, not made or endorsed by Penk Chen. No original file is bundled. MIT;
see [LICENSE](LICENSE) and [NOTICE](NOTICE).
