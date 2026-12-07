# GoPro-mount box for XIAO nRF52840 + Wio-SX1262 and a 21350 / 17350 cell

A small box with rounded edges for the same board stack and SMA whip as the tube case. It is powered by a vape cell and mounts on GoPro hardware.

Status: model checked against envelope dummies. Not printed. The GoPro parts are sized from published standards and have to be fitted on real hardware.

<p>
  <img src="renders/gopro_box_usb_end.png" width="32%" alt="Box with the buckle plate, USB end">
  <img src="renders/gopro_box_fingers.png" width="32%" alt="Box with the fingers plate">
  <img src="renders/gopro_box_lid_loaded.png" width="32%" alt="Lid with the boards and the cell, shell off">
</p>
<p>
  <img src="renders/gopro_box_exploded.png" width="40%" alt="Exploded: shell, lid with cell and boards, buckle plate">
  <img src="renders/gopro_box_inside.png" width="30%" alt="Inside, from above">
</p>
<p>
  <img src="renders/gopro_box_sma_end.png" width="32%" alt="SMA end, recessed bulkhead">
  <img src="renders/gopro_fingers.png" width="32%" alt="Fingers plate">
  <img src="renders/gopro_fingers_tape_side.png" width="32%" alt="Fingers plate, tape pocket">
</p>

<p>
  <img src="renders/gopro_box_on_buckle.png" width="32%" alt="Fingers bottom on a GoPro buckle with its thumbscrew, in a GoPro base">
  <img src="renders/gopro_box_on_buckle_exploded.png" width="32%" alt="Box, buckle and base apart">
  <img src="renders/gopro_box_in_base.png" width="32%" alt="Buckle bottom slid into a GoPro base">
</p>

The black buckle, the thumbscrew and the grey bases in these pictures are dummies (`GoProBuckle`, `GoProThumbscrew`, `GoProBase`, `GoProBaseFingers`). They show how the box goes on standard GoPro hardware and are never printed. The bases follow j-h-a's base; the buckle is a simplified three-prong one.

## Layout

Outside: 26.7 × 28.8 × 85.2 mm (W × H × L), with every edge rounded (R2.5 outside, R1.5 inside). With the buckle plate it is 38.8 mm high. The buckle plate is 43 mm wide, because the buckle's arms straddle the base.

- **Order:** in line, as in the tube prototypes. The boards sit at the USB end, the cell behind them, and the SMA in the rear wall.
- **Upside down:** the stack and the cell lie upside down. The XIAO, with its USB-C, buttons and pads, faces the bottom, and the Wio's pins point up, 0.5 mm under the ceiling. The stack is pushed as far up as it goes, so the pigtail climbs as little as possible to its channel over the cell.
- **Lid (the orange bottom):**
  - It is 12.1 mm deep.
  - The USB-C hole sits wholly in its front wall, with 1.5 mm of wall below and above, so no tab is needed.
  - It carries a support under the XIAO's rear end and the saddles for the cell.
- **Shell:**
  - It comes down over everything.
  - Ribs press on the Wio's pin-free ends.
  - A stop behind the Wio, left of its U.FL plug, keeps the stack from sliding back off the USB hole.
  - Split saddles sit over the cell, with the pigtail channel running between them.
- **SMA:** sunk as in the tube case. An outside recess, Ø10.2 × 5 mm, takes the antenna's base and the outer nut, so the whip's joint sits inside the box's outline. Inside, a boss thickens the rear wall to 7 mm, and the inner nut sits on it. The SMA is centred between the rear posts, as high as the recess allows.
- **Pigtail:** the U.FL pigtail runs from the Wio, over the cell in its channel, and down to the SMA. Behind the inner nut, 5 mm are left free for it to bend (`PigtailRoom`).
- **Joint and screws:**
  - The lid's rim has a tongue that fits into a rabbet in the shell, inside the wall thickness.
  - Three M3 screws come up through the lid into heat-set inserts in full-height posts: two in the rear corners, and one in the front left corner of the cell bay. The Wio's U.FL plug takes the right side there.
- **Cell:** the pocket takes a 21350 of up to Ø21.5 × 37 mm, including tape and the soldered tabs. A 17350 goes in through `Sleeve17350`, a printed tube with Ø21.5 outside and Ø17.6 inside.

## Bottoms

| Bottom | Parts | Screws |
|---|---|---|
| Flat | `Lid` alone | M3 × 12 socket head, heads sunk 3 mm in the lid |
| GoPro quick-release buckle | `Lid` + `GoProPlate` | M3 × 18 countersunk, through plate and lid |
| GoPro fingers, for a buckle and thumbscrew | `Lid` + `GoProFingers` | M3 × 18 countersunk |

`GoProPlate` is the quick-release buckle itself; the device slides straight into a GoPro base:

- **Tongue:** a T-shaped tongue that slides under the base's rails, with a groove for the base's centre ridge.
- **Arms:** two sprung arms outside the base's walls. Their teeth snap behind the walls' far end; to release, squeeze the ribbed ends.
- **Source of dimensions:** the base dimensions come from Jay Abbott's [go-pro-mounts](https://github.com/j-h-a/go-pro-mounts) (WTFPL). They are the `Qr*` values in the sheet.

`GoProFingers` carries the two standard GoPro fingers: 3 mm wide, a 3.5 mm slit, R7.5 ends and an M5 hole.

- **Position:** a third of the way from the SMA end, on the side with two screws.
- **Rounding:** their free edges are rounded R0.8 and their roots R1.2.
- **Tape pocket:** on the face against the lid, a 0.3 mm pocket takes double-sided tape, clear of the screws. Printed face down, its ceiling bridges about 12 mm in the first layers. They take a buckle's three fingers and its thumbscrew, which runs across the box. The values are from Michal Valášek's [GoProScad](https://github.com/ridercz/GoProScad) (MIT) and are the `Finger*` values in the sheet.

## Assembly

1. Press the heat-set inserts into the shell's posts, and fit the SMA bulkhead in the rear wall.
2. With the lid open side up:
   1. Lower the stack in, XIAO down, 1.5 mm back from its place.
   2. Slide it forward until the USB-C sits in its hole.
   3. Plug in the pigtail, lay the cell on its saddles, and solder the leads and your protection board.
3. Put the shell on and screw it down from below, through the plate if you use one.

## Print

| Part | Orientation | Supports |
|---|---|---|
| `Shell` | ceiling down | none |
| `Lid` | floor down | none; the USB hole bridges 10-13 mm |
| `GoProPlate` | standing on its Z = 0 end; tongue and arms are chamfered 45° there | none |
| `GoProFingers` | plate down, fingers up | none |
| `Sleeve17350` | standing | none |

Heat-set inserts: M3, hole Ø4.0 × 6 mm (`InsertHole`, `InsertDepth`). Change them to suit your inserts.

## Rebuild and check

```powershell
cd gopro-box
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\build_gopro_box.py | Select-String 'BUILD_GOPRO_CHECK='
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\check_gopro_box.py | Select-String 'GOPRO_CHECK='
Start-Process "D:\Program Files\FreeCAD 1.1\bin\freecad.exe" -ArgumentList "$PWD\scripts\set_view_and_snap.py" -WorkingDirectory $PWD -Wait
```

The check covers:

- overlaps between the parts and with the dummies (cell, board stack, USB receptacle and plug, SMA);
- the buckle plate in a GoPro base, and the fingers plate on a three-prong buckle with its thumbscrew, the buckle in its base;
- the assembly moves: the stack in and forward into its hole, the cell in, the shell down;
- a clear path for each screw;
- every face that prints facing down.

Geometry only, not a physical fit.

## Open

- The buckle and finger fit on real GoPro hardware.
- The real cell size with tape and tabs, and where your protection board goes.
- There is no seal at the joint and no lanyard point.
