# Moxon 868 MHz clip-on antenna

A directional Moxon rectangle for the tube case. It replaces the whip: it clips onto the antenna end of the case and plugs into the same SMA connector.

Status: modelled and checked against the case model. Not printed and not tuned.

## Why a Moxon

- About 5-6 dBi forward gain and a front-to-back ratio of 15-25 dB, from a flat rectangle 123 × 46 mm.
- 50 Ω feed: the coax goes straight onto the driven element, with no matching network.
- One plane: easy to print as a frame that holds bent wire.

Use it for a fixed point-to-point link, for example a window node aimed at a repeater. In a pocket or on a backpack, the whip is better: it is omnidirectional.

## Dimensions

Polarisation: vertical, the same as Meshtastic and MeshCore whips. The elements run vertically.

```
          A (element width)
   ┌───────────────────────────┐      ┐
   │  driven element           │      │ B  tail of driven element
   └──┐ feed in the centre  ┌──┘      ┘
                                      ┐ C  gap between tails
   ┌──┘                     └──┐      ┘
   │  reflector                │      ] D  tail of reflector
   └───────────────────────────┘
   E = B + C + D  (overall depth)
```

Drawn horizontally for clarity. On the device the rectangle stands on edge with A vertical.

Cebik's equations (the algorithm behind AC6LA's MoxGen) give, for 868 MHz (λ = 345.4 mm):

| Wire Ø | A | B | C | D | E |
|---|---|---|---|---|---|
| 1.5 mm | 123.5 | 15.3 | 6.8 | 24.0 | 46.1 |
| 1.8 mm | 123.4 | 15.1 | 7.0 | 24.0 | 46.1 |
| 2.0 mm | 123.3 | 14.9 | 7.2 | 24.0 | 46.1 |

All dimensions are in mm, measured between wire centres.

Mobilefish's 4NEC2 design for 868 MHz with 1.8 mm wire gives a noticeably different set: A 117.65, B 17.33, C 3.43, D 24.76, E 45.53. Treat both as starting points. Cut the tails 2-3 mm long and trim them while watching SWR on a NanoVNA, until the minimum sits at 868-869 MHz. Trimming the tails widens gap C.

### Measured: round 1 (2026-12-04, LiteVNA64, NanoVNA Saver 0.7.3)

The first frame, built with Cebik's 1.5 mm values (A 123.5, B 15.3, C 6.8, D 24.0), was measured on its own, held in the air:

- **Resonance:** the SWR minimum is **1.09 at 821 MHz**, at 54 − j1 Ω. The shape is right, but the antenna is electrically about 6 % too long. The PETG grooves around the wire slow the wave; Constantine's dimensions are corrected for this, and these were not.
- **At 869.618 MHz** (the frequency in use): SWR 1.83, return loss −10.6 dB, impedance 82 + j23 Ω.

The frame is therefore rebuilt scaled by 0.952: **A 117.6, B 14.6, C 6.5, D 22.8, E 43.9 mm**. That should resonate near 862 MHz, deliberately a little low, because the tails can only be filed shorter. File the driven element's tails up to 869.6 MHz; the files are in `Antennas/AntenneTest/` outside this repository.

Tuning the round 1 frame by filing the tails, with each step measured on the same setup:

| Step | SWR minimum | SWR at 869.618 MHz | Impedance at 869.618 MHz, Ω |
|---|---|---|---|
| as built | 1.09 at 820.6 MHz | 1.83 | 82 + j23 |
| driven tails −1 mm each | 1.11 at 835.0 MHz | 1.46 | 69 + j12 |
| reflector tails −2 mm each | 1.03 at 840.3 MHz | 1.44 | 64 + j15 |
| driven −1 mm, reflector −3 mm more | 1.19 at 866.7 MHz | **1.19** | 46 + j7 |

- **Result:** after −2 mm on each driven tail and −5 mm on each reflector tail, the SWR is 1.19 at 869.618 MHz, and 1.5 or less from 850 to 887 MHz.
- **Sensitivity:** about 14 MHz per mm of each driven tail and about 2.7 MHz per mm of each reflector tail.
- **Proportions:** the gaps grew to about 14 mm, away from the Moxon's proportions, so the front-to-back ratio may be below theory. It is not measured yet.

In the rebuilt frame the tail grooves run 3 mm past the nominal tail ends (`TailGrooveExtra`), so the wire you cut, not the plastic, sets each tail; 0.5 mm of wall stays between facing groove ends. Straight lengths to cut, along the wire centre line, bends included:

- **Driven element:** two halves of 71.8 mm each, from the 1 mm feed gap to the tail tip.
- **Reflector:** one piece of 161.1 mm.

Cut at these lengths and file the driven tails up to frequency, in steps of 0.3-0.5 mm.

The sleeve balun does not set the frequency. It only stops current on the outside of the coax. Shortening or lengthening it detunes the choke, and the reading then wanders with the cable and your hand, but it does not move the antenna's resonance. Tune with the element tails.

Wire: bare solid copper, 1.5 mm as in Constantine's design. framboise314 used 1.7 mm mains-cable core in the same grooves. For a different wire, set `WireDiameter` in the sheet; the grooves are wire + 0.1 mm. Flat-filed tips make the gap precise.

## Feed

This follows Constantine's design, as built by framboise314.

- **Gap:** bend the driven element whole, mark its middle in the grooves, cut it there, and file the gap to 1 mm (`FeedGap`).
- **Coax:** RG316 pigtail with an SMA male plug, 15 cm. The centre conductor goes to one half, the braid to the other, with leads as short as possible.
- **Device end:** the plug must mate with the device's bulkhead connector. Check whether yours is SMA or RP-SMA.
- **Sleeve balun:**
  1. Strip the braid off a 70-90 mm piece of RG316 and slide it over the feed cable.
  2. Stretch it to exactly 59.6 mm (`BalunLength`), the quarter wave on the cable's FEP jacket, with its free end about 8 mm from the feed (`FeedLead`).
  3. Remove a 3-4 mm ring of the cable's jacket at the far end, about 64 mm from the cable end, and solder the sleeve to the cable braid there.
  4. Its end near the feed stays free and must not touch the braid. Hold it there with a ring of heat-shrink, and cover the solder joint with heat-shrink.

  Slide the heat-shrink on before you start soldering.
- **Cable route:** the coax leaves the feed at a right angle to the elements, along the centre line, across the reflector, and only then turns down to the device.

## Clip-on mount

Two printed PETG parts, glued together with epoxy, modelled in `cad/moxon_868_clip.FCStd`.

Status: modelled and checked against the case model. Not printed and not tuned.

<p>
  <img src="renders/clip_iso.png" width="32%" alt="Clip on the antenna end of the case">
  <img src="renders/clip_cable_side.png" width="32%" alt="Coax side">
  <img src="renders/clip_wire_side.png" width="32%" alt="Wire side">
</p>
<p>
  <img src="renders/clip_mount.png" width="40%" alt="Mount on the rear end, frame hidden">
  <img src="renders/clip_mount_top.png" width="40%" alt="Mount seen from the antenna end">
</p>
<p>
  <img src="renders/clip_feed_top.png" width="40%" alt="Feed ramp, coax side">
  <img src="renders/clip_feed_wire_side.png" width="40%" alt="Feed pocket, wire side">
</p>

The lanyard lug stays free. Nothing on the case changes.

**`ClipMount`**
- **Plate:** a 3 mm half plate lies on the rear face, on the SMA half. It stops 0.95 mm short of the lug neck, and that straight edge keeps the clip from turning.
- **Plug hole:** Ø11, so the plug and its nut pass through.
- **Skirt:** a C-shaped skirt, 2 mm thick and open by 140° over the lug side. It grips the flange and the smooth rear band of the sleeve with 0.1 mm interference, and leaves the lock marks visible.
- **Channel:** on the outside of the skirt, a channel holds the tongue at the bottom of the frame's reflector bar.

**`MoxonFrame`**
- **Strips:** thin 4 × 3.6 mm strips along the outline, with 8 mm gussets in the inner corners.
- **Position:** the Moxon outline stands beside the case on the SMA side, in the plane of the case axis. The reflector is next to the case and the driven element is farthest out, so the beam points away from the device.
- **Coax route:** a 7 × 7.8 mm boom runs along the centre line from the driven element, back over the case, to a post above the plug. A gusset sits under the R12 coax bend.
- **Wire grooves** (1.6 mm) run on the bed side of the strips. They have a 45° pointed roof, so they print without bridges. Their flat ends sit exactly at the wire ends, which moulds both tail gaps and the 1 mm feed gap to size.
- **Coax channel** (4.4 mm) runs on top of the boom. It is wide enough for the balun sleeve with heat-shrink: Constantine widened his after builders struggled to press the cable in.
- **Balun:** the sleeve runs from about 8 mm behind the feed, across the reflector, round the bend, and ends on the post. Plastic keeps it 2 mm off the reflector wire, so it needs no Kapton.
- **Feed ramp:** over the last 15 mm before the driven element (`RampLength`), the channel slopes down through a wider boss. The cable then reaches the gap in the wire plane, its axis only 0.5 mm off the wire's, its underside flush with the bed face. The centre conductor and braid run about 1.5 mm straight onto the wire ends, as in Constantine's drawing. Do not loop the leads: every extra millimetre adds inductance and radiates.
- **Feed pocket:** on the wire side, with a 1 mm separator between the wire ends, for the solder joints.

**What holds it.** The plug passes through the plate and stops it sliding sideways. The coax lies in the frame's groove and is screwed to the jack, so the clip cannot lift off either. Unscrew the plug to take the antenna off.

**Size.** The antenna rises 128 mm above the rear face and reaches 54 mm beyond the case side. The frame is lifted 25 mm (`FrameLift`): its lower wire is 4.4 mm above the rear face, so no element runs alongside the battery or the internal antenna cable on the -Y side. The reflector bar runs on below the frame as a tongue into the mount's channel. Wire centres: Moxon A 117.6, E 43.9. Printed volume is 4.4 + 9.3 cm³, about 17.4 g solid.

### Print

STL files in `stl/`, already in print orientation:

| File | Size, mm | Orientation |
|---|---|---|
| `moxon_868_clip_mount.stl` | 39.2 × 35.6 × 16.0 | plate down, skirt and channel rising |
| `moxon_868_clip_frame.stl` | 140.8 × 65.2 × 7.8 | wire side down, grooves open onto the bed |

- **Supports:** none needed. Neither part has a face pointing down off the bed.
- **Settings:** PETG, 0.2 mm layers, 40 % infill (as Constantine), 3 perimeters, 3 mm brim, elephant-foot compensation on. The groove mouths are on the bed, and a squashed first layer would narrow them.
- **Slicer check:** PrusaSlicer 2.9.6 reports both meshes manifold and raises no stability warnings. With the Creality Ender-3 and Generic PETG profiles it estimates 1 h 25 min and 11.3 g for the frame, and 41 min and 5.3 g for the mount.
- **Material:** use PETG for the frame. The plastic beside the wire shifts the tuning, and Constantine's figures are for PETG.

### Assembly

1. Bend the wire into the grooves from the middle of each element outwards. Leave the tails 2 to 3 mm long and fix them with a few drops of glue.
2. Make the balun on the coax (see Feed), then solder the coax in the feed pocket, out of the frame so the PETG does not melt. The centre conductor goes to one half of the driven element and the braid to the other. Press the cable into its channel. About 9.2 cm of coax runs from the plug to the feed; a 15 cm pigtail is enough.
3. Slide the reflector tongue into the mount's channel, towards the case, and glue it with epoxy.
4. Push the skirt over the rear end along the case axis, with the plug passing through the plate. Screw the plug on.
5. Trim the tails with a NanoVNA on the coax until the SWR minimum is at 868-869 MHz.

### Rebuild and check

All dimensions live in the `Parameters` sheet of the clip document. Edit the sheet, then rebuild the shapes from it, check them, export the STL files (a mesh that stays dirty is not written), and restore the view data:

```powershell
cd moxon-868-clip
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\build_clip.py | Select-String 'BUILD_CLIP_CHECK='
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\check_clip.py | Select-String 'CLIP_CHECK='
& "D:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" scripts\export_stl.py | Select-String 'EXPORT_CHECK='
Start-Process "D:\Program Files\FreeCAD 1.1\bin\freecad.exe" -ArgumentList "$PWD\scripts\set_view_and_snap.py" -WorkingDirectory $PWD -Wait
```

The check passes only if its `CLIP_CHECK=` line prints. It covers:

- the skirt's grip and no other contact with the case;
- no overlap between the parts, the plug, the wire, the coax and the balun;
- the balun's distance from the reflector wire;
- the clip sliding onto the rear end along the axis;
- the gaps to the lug;
- the Moxon size as built;
- every face that prints facing down.

These are geometry checks against the case model and envelope dummies. They are not a physical fit and say nothing about SWR. `CaseEnd` is a static copy of the case's rear end: re-create it (delete the object and rebuild) if the lug or flange changes.

Still open:
- The plug length (28 mm assumed) sets how high the boom sits. The bulkhead type (SMA or RP-SMA) decides which pigtail to buy.
- The 0.952 scale comes from one measurement of one frame. Expect to file the tails, and measure again after each step.

## Sources

- AC6LA Moxon Rectangle Generator: https://ac6la.com/moxgen1.html
- Cebik's online Moxon calculator: https://antenna2.github.io/cebik/content/moxon/moxpage.html
- Mobilefish, LoRa part 49, 868 MHz Moxon build: https://www.mobilefish.com/download/lora/lora_part49.pdf
- Mobilefish 4NEC2 model: https://www.mobilefish.com/download/lora/moxon_868mhz_4nec2.nec.txt
- Constantine, "Yet another 868MHz Moxon antenna" (sleeve balun, 1.5 mm wire, PETG): https://www.printables.com/model/1440866-yet-another-868mhz-moxon-antenna
- framboise314, the same design built and measured on a NanoVNA: https://www.framboise314.fr/antenne-moxon-meshtastic-diy/
- Qczek, thin printed Moxon frame: https://qczek.beyondrc.com/moxon-antenna-for-lrs-tx/
