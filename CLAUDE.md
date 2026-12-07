# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

A parametric FreeCAD 1.1.3 enclosure, not a software project. There is no build or test framework. The model is edited by Python scripts run with `freecadcmd`; the user also opens it in the FreeCAD GUI.

## Rules

- **Scripts save only their own document:** the tube case's `cad/xiao_wio_18650_tube_case.FCStd`, or a side project's own file (see *Side projects*). Check that FreeCAD is not showing that file before saving, or the GUI copy and the file diverge.
- **A `freecadcmd` save drops the GUI data** (colours, visibility). Afterwards run `freecad scripts/set_view_in_gui.py` from the repository root, with FreeCAD otherwise closed. Add new visible parts to its `STYLE` table.
- **Do not export STL or slice until the user says the model is finished.** `stl/` is stale after any model change until then.
- **Each change is a new `scripts/apply_*.py`** that edits and saves the document, followed by `scripts/check_stage_29_32.py`, `scripts/render_sections.py`, and a note in `docs/design-log-ru.md` (Russian, compact style).
- **Write to the user in Russian;** keep code, file names and README in English.

## Checks

```bash
freecadcmd scripts/check_stage_29_32.py
```

The exit code is always 0. A script passed only if its `<NAME>_CHECK=` line appears; a failure prints `Exception while processing file`. The marker can come before FreeCAD's banner, so don't `tail` the output.

- **Geometry only:** checks compare parts with envelope dummies, so never report them as a physical fit.
- **False failures:** bounding-box sweeps fail on cylinders and L-shaped parts, so `lift()` starts cylinders at the axis and the clamp is swept block by block. `BoundBox` overestimates filleted shapes; use `optimalBoundingBox(True, True)`.
- **Scratch copies first:** try risky edits on a copy by setting `XIAO_TARGET` to it.

## Model

- **Axes:** Z from the antenna end (negative Z: flange and lug) to the USB end. +Y is up, where the battery and boards go in. The battery axis is at `BatteryCenterY`; the board stack is placed by `WioBottomY` and `StackTopY`.
- **Parameters:** the `Parameters` spreadsheet, aliases on column B. Add new dimensions there, not as literals.
- **Printed parts:** `ChassisFinal`, `SleeveFinal`, `BoardClamp`, `Shutter`.
- **Dummies:** `Battery`, `Electronics`, `BoardStackModel` (CC0 model by zuberio; two PCB solids are invalid, test them by bounding box), `AntennaCable` (static spline), `BatteryButton` (measured plus button), `USBConnector` (the USB-C beyond the PCBs; the plug path starts at its tip), `NegativeContact`, `PositiveContact`, `SpringEnvelope`.
- **Chassis:** a linear chain of Part booleans ending in `ChassisFinal`; `ChassisBlank` fuses `ChassisCore` with the filleted `RearBody`.
- **Static shapes:** bayonet lugs and slots, `RibCage`, `AntennaCable`, `ChassisMarkTool` and `SleeveMarkTool` are computed, and the rear-body and front-crest fillets store edge numbers. `scripts/rebuild_static.py` rebuilds all of them from the sheet; other scripts import it (`rebuild_all`, `rebuild_rib_cage`, ...). Run it after any parameter change that touches them.
- **Finding objects:** internal names are generic; look objects up with `doc.getObjectsByLabel("...")[0]`.
- **Sleeve chain end:** `SleeveLipped` also fuses `SleeveConeRing`, the skirt over the flange cone. `SleeveNotched` → `SleeveRibbed` (fuse with `RibCage`) → `SleeveRibRim` (front crest fillet, by edge number) → object `SleeveMarked`, labelled `SleeveFinal` (lock line).
- **Chassis additions:** `ChassisSeamCone` sits between `ChassisBlank` and `ChassisBore`; `ChassisFingerNotch` and `ChassisMarks` sit right before `ChassisFinal`. `ChassisPositiveFace` cuts `PositiveFaceTool`, the open plate-sized window: no slot narrower than the printer can make, the plates are glued.
- **Lattice method:** cut disjoint windows from one shell; each window is a ruled loft between two rounded rhombi, wider outside (draft) and scaled with the radius. Sweeping crossing helical ribs took 16 minutes and gave an invalid solid.
- **Slow checks:** `check_stage_29_32.py` takes about 7 minutes, `rebuild_static.py` about 4, `apply_guard_marks.py` about 5; run them in the background.
- **History:** `scripts/apply_*.py` record the build in order and cannot be replayed on the finished file.

## Side projects

Each lives in its own folder with `cad/`, `scripts/`, `renders/` and a `README.md` that gives its layout, parts, print orientation and open items. Read that README first. Unlike the tube case, each is rebuilt from scratch by one `build_*.py` from its `Parameters` sheet (it creates the document on the first run), so change the sheet or the script and rebuild; there are no `apply_*.py` stages.

| Folder | Document | Build / check markers | State |
|---|---|---|---|
| `moxon-868-clip/` | `moxon_868_clip.FCStd` | `BUILD_CLIP_CHECK=`, `CLIP_CHECK=`, `EXPORT_CHECK=` | Printed and tuned on a LiteVNA; committed |
| `box-case/` | `xiao_wio_18650_box.FCStd` | `BUILD_BOX_CHECK=`, `BOX_CHECK=` | Two-deck box with sliding lids; superseded by `gopro-box`; not committed |
| `gopro-box/` | `xiao_wio_gopro_box.FCStd` | `BUILD_GOPRO_CHECK=`, `GOPRO_CHECK=` | Current design, SMA; not printed; not committed |
| `gopro-box-n/` | `xiao_wio_gopro_box_n.FCStd` | `BUILD_GOPRO_N_CHECK=`, `GOPRO_N_CHECK=` | `gopro-box` with an N-female bulkhead; not committed |

- **Running:** from the project folder, `freecadcmd scripts/build_*.py`, then `scripts/check_*.py`, then the GUI pass for colours and pictures:
  ```powershell
  Start-Process "D:\Program Files\FreeCAD 1.1\bin\freecad.exe" -ArgumentList "$PWD\scripts\set_view_and_snap.py" -WorkingDirectory $PWD -Wait
  ```
  It writes `renders/gui.log` (`saved` on success). It turns off navigation animations while it runs and closes the document before the window, or FreeCAD stops on an "unsaved document" dialog. Look at the pictures: they catch what the checks miss.
- **Board stack:** the GoPro boxes and `box-case` copy `BoardStackModel` and `USBConnector` from the tube case document (read only), turned and moved into place. Their PCB solids are invalid, so checks use bounding boxes split into the board and the USB nose.
- **GoPro boxes:** inline as in the tube (SMA end Z = 0, USB end Z = L), stack and cell upside down so the USB-C hole is wholly in the `Lid` (the bottom). `Shell` comes down over it; three M3 screws from below into heat-set inserts in the shell's posts. Bottoms: flat `Lid`, `GoProPlate` (integrated quick-release buckle), `GoProFingers` (two fingers at L/3, rounded, 0.3 mm tape pocket). `GoProBase`, `GoProBuckle`, `GoProThumbscrew`, `GoProBaseFingers` are dummies for pictures and clearance checks only. GoPro dimensions come from j-h-a/go-pro-mounts (WTFPL) and ridercz/GoProScad (MIT); the user will not measure them and fits them by test prints.
- **`gopro-box-n`:** the rear wall belongs wholly to the shell so the N hole is not split by the joint. The N connector's `N*` values are estimates from product photos; replace them with the user's measurements when they come. The pigtail needs about 8 cm of free 1.13 mm cable.
- **Moxon:** the README holds the tuning table. The user's VNA files are in `D:\GitHub\Meshcore\Antennas\AntenneTest\` (outside the repo). Sensitivity: driven tails about 14 MHz per mm, reflector about 2.7 MHz per mm. Target 869.618 MHz.
- **Printing:** the user prints PETG on an Ender-3. Slice with `prusa-slicer-console.exe` profiles "Creality Ender-3 (0.4 mm nozzle)", "0.20 mm NORMAL (0.4 mm nozzle) @CREALITY", "Generic PETG @CREALITY", `--fill-density 40% --perimeters 3 --brim-width 3`; only when the user asks. G-code and 3MF stay out of git.
- **User's hardware:** heat-set inserts M3×3×4.2 (thread, length, outside diameter), M2.5×3×3.5 and M4×4×5. The boxes use M3: hole Ø4.0, screws M3×12 socket head (flat bottom) or M3×18 countersunk (with a plate).
- **Do not commit** `Examples/`, `moxon-868-clip/Reference/` or any third-party file of unknown or non-commercial licence. Strip metadata from photos. Commit and push only when the user asks.
