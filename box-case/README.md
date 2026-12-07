# Two-deck box case for XIAO nRF52840 + Wio-SX1262 + 18650

A flat alternative to the tube case. The tube was hard to handle: it rolls, the sleeve twists on a bayonet, and things clip onto it badly. This box stacks the cell above the boards. Each deck closes with its own sliding dovetail lid.

Status: first model, checked against envelope dummies. Not printed.

<p>
  <img src="renders/box_closed.png" width="32%" alt="Box closed">
  <img src="renders/box_open.png" width="32%" alt="Both lids slid half out">
  <img src="renders/box_open_bottom.png" width="32%" alt="From below, board lid half out">
</p>
<p>
  <img src="renders/box_side_xray.png" width="48%" alt="Side view through the body">
  <img src="renders/box_end_usb.png" width="20%" alt="USB end">
  <img src="renders/box_end_sma.png" width="20%" alt="SMA end">
</p>

## Layout

Outside: 23.6 × 46.3 × 76.7 mm (W × H × L). About 35 g of PETG.

- **Upper deck: the 18650.**
  - The cell lies along the box on the divider.
  - The minus plate is glued into a recess in the antenna-end wall, with the spring working at 2.5 mm.
  - The plus plate drops into a slot at the USB end, behind a guard wall. The guard's window is narrower than the cell and open at the top. A cell put in backwards stops on the guard and does not reach the plate; this is the same reverse-battery guard as the tube case.
  - Both plates' tabs pass down through the divider to the lower deck.
- **Lower deck: the XIAO + Wio-SX1262 stack.**
  - The stack sits at the USB end, header pins down, its top 0.1 mm under the divider.
  - The USB-C slot in the end wall is open downwards, so the stack drops in from below. The board lid's end block closes the slot and forms the bottom edge of the USB opening.
  - `BoardClamp` is a frame that drops in under the Wio board. Its cross bars sit under the board's pin-free ends, and its rails run outside the pin rows. Its bar ends rest in seats in the side walls. The board lid holds it up.
- **SMA:** the bulkhead goes through the antenna-end wall, centred on the lower deck. A U.FL pigtail of 6 cm or more runs from the Wio along the empty deck.
- **Lids:**
  - **Fit:** both slide out towards the USB end in 26.6° dovetail grooves with 0.15 mm clearance. The antenna-end wall stops them going in too far.
  - **Latch:** each lid has two sprung strips along its edges, cut free by slits open at the USB end. On each strip a 0.4 mm pin clicks into a dimple in the groove.
  - **Opening:** grooves in the lid's outer face give a thumb something to push against.

## Print

| Part | Orientation | Supports |
|---|---|---|
| `BoxBody` | standing on the antenna end | none; the USB-end walls bridge the decks, about 19 mm |
| `BatteryLid`, `BoardLid` | outer face down | none |
| `BoardClamp` | flat | none |

## Assembly

1. Glue the minus plate into its recess and drop the plus plate into its slot. Lead the tabs through the divider.
2. Fit the SMA bulkhead and the pigtail. Solder the battery leads to the XIAO.
3. With the box upside down, lower the stack in, USB first, into the slot. Drop the clamp in under it and slide the board lid on until it clicks.
4. Turn the box over, put the cell in plus towards the USB end, and slide the battery lid on.

## Rebuild and check

```powershell
cd box-case
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\build_box.py | Select-String 'BUILD_BOX_CHECK='
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\check_box.py | Select-String 'BOX_CHECK='
Start-Process "D:\Program Files\FreeCAD 1.1\bin\freecad.exe" -ArgumentList "$PWD\scripts\set_view_and_snap.py" -WorkingDirectory $PWD -Wait
```

All dimensions are in the `Parameters` sheet. The board stack model is copied from the tube case at every build. The check passes only if its `BOX_CHECK=` line prints. It covers:

- overlaps between the parts and with the dummies (cell, contacts, spring, board stack, USB receptacle and plug, SMA);
- the lids sliding out;
- the cell lifting out;
- the stack and clamp dropping out;
- every face that prints facing down.

Geometry checks only, not a physical fit.

## Open

- The latch pins (0.4 mm) and strips are untested: they may need to be stiffer or softer.
- Splash protection: the dovetails are not sealed.
- There is no lanyard lug yet.
- The Moxon clip needs a new mount for the flat end.
