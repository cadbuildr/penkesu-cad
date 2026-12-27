"""The cables: the display's HDMI ribbon and four pairs of wires.

``wire(computer)`` places the two HDMI adapters and the power switch, then routes
every cable between the ports of the parts. Waypoints are in the case frame, with
the computer lying open flat. Those of the screen half turn with it, and both
cables that cross the hinge do it on its axis, so they only twist.

The original's guide says which pad goes to which, and that the ribbon is wrapped
twice and pulled out through the hinge cover. The routes, the wire sizes and the
micro-USB plugs are chosen here.
"""

from __future__ import annotations

from cadbuildr.electronics import FrameSlideSwitch
from cadbuildr.electronics.cables import End, Harness, Via
from cadbuildr.foundation import make_anchor
from cadbuildr.vendors.adafruit import HDMIFlexAdapter, flex_cable

from .dims import HINGE_Z

LID, TRAY = "lid", "tray"
AXIS = "axis"  # marks a waypoint on the hinge axis

ROLLED = (3.2, 2.6)  # the ribbon rolled up inside the hinge: outside, bore
RIBBON_BEND = 1.0
PLUG_IN = 7.0  # the display adapter stands in front of the glass, its plug not fully home
USB_PLUG = "usb-micro-b-solder"
PAIR, BATTERY_PAIR = "hookup-2c-awg28", "hookup-2c-awg26"
PAIR_BEND, BATTERY_BEND = 5.4, 6.6  # three times the pair's diameter

# where each cable passes: (half, x, y, z), + AXIS on the hinge axis
RIBBON = [
    (LID, -0.2, 4.0, 19.9),
    (LID, -0.2, 0.0, HINGE_Z, AXIS),
    (TRAY, 44.9, 0.0, HINGE_Z, AXIS),
    (TRAY, 44.9, -3.0, 20.5),
    (TRAY, 44.9, -7.5, 14.0),
    (TRAY, 44.9, -9.0, 9.0),
    # folded three deep over the computer's adapter: the ribbon is 20 cm long
    (TRAY, 44.9, -62.5, 9.0),
    (TRAY, 44.9, -62.5, 7.0),
    (TRAY, 44.9, -19.0, 7.0),
    (TRAY, 44.9, -19.0, 5.0),
]
DISPLAY_POWER = [
    (LID, -76.0, 60.0, 5.0),
    (LID, -76.0, 26.0, 5.0),
    (LID, -66.0, 17.8, 5.0),
    (LID, -15.0, 17.8, 5.0),
    (LID, -15.0, 12.0, 15.0),
    (LID, -13.0, 5.6, 18.9),
    (LID, -10.0, 0.0, HINGE_Z, AXIS),
    (TRAY, 53.4, 0.0, HINGE_Z, AXIS),
    (TRAY, 53.4, -7.0, 16.0),
    (TRAY, 53.4, -11.0, 6.6),
    (TRAY, 53.4, -22.0, 6.6),
    (TRAY, 76.4, -28.5, 7.2),
]
COMPUTER_POWER = [
    (TRAY, 3.3, -36.0, 3.7),
    (TRAY, 22.0, -36.0, 3.7),
    (TRAY, 36.0, -32.0, 1.2),
    (TRAY, 62.0, -21.0, 1.2),
    (TRAY, 74.0, -18.5, 7.0),
    (TRAY, 81.0, -17.9, 7.02),
]
BATTERY_LEAD = [
    (TRAY, -6.0, -36.0, 1.3),
    (TRAY, 30.0, -45.0, 1.3),
    (TRAY, 62.0, -47.0, 1.3),
    (TRAY, 72.0, -60.6, 1.3),
    (TRAY, 91.2, -60.6, 1.3),
    (TRAY, 91.2, -52.0, 1.3),
    (TRAY, 91.2, -41.0, 8.22),
    (TRAY, 91.2, -17.9, 8.22),
]
SWITCH_WIRES = [
    (TRAY, 88.6, -17.9, 7.02),
    (TRAY, 88.6, -50.0, 7.02),
    (TRAY, 92.0, -63.2, 5.0),
]


def wire(computer) -> Harness:
    """Add adapters, switch and cables to a :class:`~penkesu.Penkesu`. Returns the
    harness, for its lengths and its checks."""
    display, pi = computer.display, computer.computer
    power, battery, chassis = computer.power_board, computer.battery, computer.chassis
    halves = {LID: computer.screen, TRAY: chassis}

    lid_plug = computer.put("hdmi_adapter_lid", HDMIFlexAdapter("3550", engagement=PLUG_IN),
                            "plug", display.port("J-HDMI"))  # fmt: skip
    pi_plug = computer.put("hdmi_adapter_computer", HDMIFlexAdapter("3552"), "plug",
                           pi.port("J-HDMI"))  # fmt: skip
    switch = computer.put("power_switch", FrameSlideSwitch(), "front",
                          chassis.interface("power_switch"))  # fmt: skip

    def route(name, points):
        """Waypoints fixed to the half of the case they pass through."""
        out = []
        for i, (half, *xyz) in enumerate(points):
            axial = xyz[-1] == AXIS
            anchor = make_anchor(f"cable_{name}_{i}", tuple(xyz[:3]))
            out.append(Via(halves[half].add_anchor(anchor), link=half, axial=axial))
        return out

    def pad(board, port, label, lead=0.0):
        return End(board.interface(port), label=label, link=TRAY, lead=lead)

    h = Harness("PNK-200 HARNESS")
    h.run("RIBBON", flex_cable(rolled=ROLLED),
          start=End(lid_plug.port("J1"), label="Display adapter", link=LID, lead=1.2),
          end=End(pi_plug.port("J1"), label="Raspberry Pi adapter", link=TRAY, lead=1.0),
          via=route("ribbon", RIBBON), slack=1.0, bend_radius=RIBBON_BEND)  # fmt: skip
    h.run("DISPLAY-POWER", PAIR,
          start=End(display.port("J-TOUCH"), USB_PLUG, "Display, TOUCH", LID),
          end=pad(power, "port_OUT", "PowerBoost, 5V OUT and GND"),
          via=route("display_power", DISPLAY_POWER), bend_radius=PAIR_BEND)  # fmt: skip
    h.run("COMPUTER-POWER", PAIR,
          start=End(pi.port("J-PWR"), USB_PLUG, "Raspberry Pi, PWR IN", TRAY),
          end=pad(power, "port_5V-GND", "PowerBoost, 5V and G"),
          via=route("computer_power", COMPUTER_POWER), bend_radius=PAIR_BEND)  # fmt: skip
    h.run("BATTERY", BATTERY_PAIR,
          start=pad(battery, "lead", "Battery", lead=2.0),
          end=pad(power, "port_BAT-GND", "PowerBoost, Bat and GND"),
          via=route("battery", BATTERY_LEAD), bend_radius=BATTERY_BEND)  # fmt: skip
    h.run("SWITCH", PAIR,
          start=pad(power, "port_EN-GND", "PowerBoost, EN and GND"),
          end=End(switch.interface("terminals"), label="Power switch", link=TRAY),
          via=route("switch", SWITCH_WIRES), bend_radius=PAIR_BEND)  # fmt: skip
    computer.cables = h.build(computer)
    computer.cables.name.value = "cables"
    return h
