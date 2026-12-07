# GoPro-mount box with an N-female bulkhead

A variant of [`gopro-box`](../gopro-box/README.md) for a U.FL to N-female bulkhead pigtail, the kind with an O-ring and a nut. Everything else is the same as there: the board stack, the 21350 / 17350 cell, the three M3 screws into heat-set inserts, and the three bottoms (flat, GoPro buckle, GoPro fingers).

Status: model checked against envelope dummies. Not printed. The N connector is sized from product photos against its 5/8" thread, not from a drawing; measure yours and change the `N*` values.

<p>
  <img src="renders/gopro_box_n_end.png" width="32%" alt="N end">
  <img src="renders/gopro_box_exploded.png" width="32%" alt="Exploded: shell with the N bulkhead, lid with cell and boards, buckle plate">
  <img src="renders/gopro_box_lid_loaded.png" width="32%" alt="Lid with the boards and the cell, shell off">
</p>
<p>
  <img src="renders/gopro_box_usb_end.png" width="32%" alt="Box with the buckle plate, USB end">
  <img src="renders/gopro_box_fingers.png" width="32%" alt="Box with the fingers plate">
  <img src="renders/gopro_box_inside.png" width="24%" alt="Inside, from above">
</p>

## What changes against `gopro-box`

Outside: 26.7 × 28.8 × 101.7 mm (W × H × L), 16.5 mm longer. The cross-section is the same; the N connector's flange fits inside it.

- **Rear wall:** it is 3 mm thick (`NPanel`) and belongs wholly to the shell, down to the bottom. The joint runs along the sides and the front only, and the lid's rear end butts against that wall. So the connector's hole is never split by the joint.
- **Hole:** a D hole, Ø16.3 with a flat 14.8 mm from the opposite side (`NHoleDiameter`, `NHoleFlat`). The flat is on the low side. It stops the connector turning. Printed ceiling down, it is the hole's roof, a 9 mm bridge instead of a sagging arch. If your connector has no flat or a deeper one, file the hole.
- **Mounting:** from the inside. The flange and O-ring sit inside against the wall, the thread passes out, and the lockwasher and nut go on outside. The O-ring seals the inner face.
- **Height:** the N axis is 15.3 mm up, as high as the flange inside and the nut on the flat of the outer face allow, close to the pigtail channel.
- **Inside, behind the wall:**
  1. O-ring, 1.5 mm;
  2. flange Ø21 × 4 mm;
  3. body step Ø13 × 7 mm;
  4. the stiff heat-shrink, 6 mm;
  5. 10 mm for the pigtail's S-bend up to its channel over the cell (`PigtailRoom`).
- **Rear posts:** they stand behind the connector's body, 19.5 mm from the rear end, instead of in the corners.

## Pigtail length

From the end of the heat-shrink to the Wio's U.FL, the pigtail needs about 8 cm: up into the channel, over the cell, and down to the plug.

- **Listing gives the cable alone:** take **10 cm**.
- **Listing measures end to end, with the N connector (about 4 cm):** take **15 cm**.
- **Spare cable:** a few centimetres can lie in the channel; more has nowhere to go.
- **Cable type:** take the grey 1.13 mm cable. It bends in the 10 mm room behind the connector and fits the 2.5 mm channel. The brown RG316 (2.5 mm) is stiffer and fills the channel. At 869 MHz over 10–15 cm, the loss of either is a few tenths of a dB.

## Assembly

1. Press the heat-set inserts into the shell's posts. Put the N bulkhead through the rear wall from inside, flange and O-ring inside, and tighten the nut outside.
2. With the lid open side up:
   1. Lower the stack in, XIAO down, 1.5 mm back from its place.
   2. Slide it forward until the USB-C sits in its hole.
   3. Lay the cell on its saddles and solder the leads and your protection board.
3. Plug the pigtail into the Wio, lay it in the channel, put the shell on and screw it down from below.

## Print

As in `gopro-box`. The shell prints ceiling down, with its rear wall standing; the N hole's flat bridges about 9 mm.

## Rebuild and check

```powershell
cd gopro-box-n
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\build_gopro_box_n.py | Select-String 'BUILD_GOPRO_N_CHECK='
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\check_gopro_box_n.py | Select-String 'GOPRO_N_CHECK='
Start-Process "D:\Program Files\FreeCAD 1.1\bin\freecad.exe" -ArgumentList "$PWD\scripts\set_view_and_snap.py" -WorkingDirectory $PWD -Wait
```

The check covers the same as `gopro-box`, and also that the N bulkhead, mounted in the shell, comes down past the lid, the cell and the stack. Geometry only, not a physical fit.

## Open

- The real N connector's dimensions: flange, body, heat-shrink, thread flat, and how long its thread is in front of the O-ring. With 3 mm of wall and a 5 mm nut, the model leaves about 18 mm of thread outside for the antenna.
- The pigtail's S-bend in 10 mm has to be tried with the real cable.
- The GoPro buckle and finger fit, as in `gopro-box`.
