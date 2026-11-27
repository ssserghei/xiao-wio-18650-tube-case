"""Read-only check of moxon_868_clip.FCStd (run with freecadcmd; passed only if CLIP_CHECK= prints).

Geometry against the case model and envelope dummies only: not a physical fit, not an RF test.
"""
import hashlib
import json
import os

import FreeCAD as App
import Part

try:
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    HERE = os.getcwd()
HERE = os.environ.get("MOXON_DIR", HERE)
TARGET = os.environ.get("MOXON_TARGET", os.path.join(HERE, "cad", "moxon_868_clip.FCStd"))
V = App.Vector


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def overlap(a, b):
    return a.common(b).Volume


before = digest(TARGET)
doc = App.openDocument(TARGET)
get = lambda label: doc.getObjectsByLabel(label)[0]
sheet = get("Parameters")
p = lambda name: float(getattr(sheet.get(name), "Value", sheet.get(name)))
mount = get("ClipMount").Shape
frame = get("MoxonFrame").Shape
case = get("CaseEnd").Shape
wire = get("MoxonWire").Shape
plug = get("SmaPlug").Shape
coax = get("Coax").Shape
balun = get("Balun").Shape
out = {}

for name, part in (("mount", mount), ("frame", frame)):
    assert part.isValid() and len(part.Solids) == 1, (name, part.isValid(), len(part.Solids))
    out[name + "_cm3"] = round(part.Volume / 1000, 2)
out["mass_g_solid_petg"] = round((mount.Volume + frame.Volume) / 1000 * 1.27, 1)
both = mount.fuse(frame)
bb = both.BoundBox
out["height_above_face"] = round(p("BackFaceZ") - bb.ZMin, 1)
out["reach_beside_case"] = round(-bb.YMin - p("CaseRadius"), 1)

# The skirt grips with a designed interference; everything else must stay clear of the case.
r = p("CaseRadius")
grip_zone = Part.makeCylinder(r + 0.01, 60, V(0, 0, -30)).cut(Part.makeCylinder(r - p("SkirtInterference") - 0.01, 60, V(0, 0, -30)))
skirt_overlap = overlap(mount, case)
out["skirt_grip_overlap_mm3"] = round(skirt_overlap, 2)
stray = mount.common(case).cut(grip_zone).Volume
out["mount_overlap_outside_grip"] = round(stray, 4)
assert stray < 1e-3, stray
assert skirt_overlap > 1.0, skirt_overlap

checks = (("frame_case", frame, case, 1e-3), ("frame_plug", frame, plug, 1e-3), ("mount_plug", mount, plug, 1e-3),
          ("mount_frame", mount, frame, 1e-3), ("frame_wire", frame, wire, 0.05), ("frame_coax", frame, coax, 0.05),
          ("mount_coax", mount, coax, 1e-3), ("mount_wire", mount, wire, 1e-3),
          ("frame_balun", frame, balun, 0.05), ("mount_balun", mount, balun, 1e-3))
for name, a, b, limit in checks:
    vol = overlap(a, b)
    out["overlap_" + name] = round(vol, 4)
    assert vol < limit, (name, vol)
out["gap_mount_frame"] = round(mount.distToShape(frame)[0], 3)
out["gap_plate_hole_to_plug"] = round(mount.distToShape(plug)[0], 3)
out["gap_frame_to_case"] = round(frame.distToShape(case)[0], 2)
# The balun crosses the reflector: plastic must keep them apart.
out["gap_balun_to_wire"] = round(balun.distToShape(wire)[0], 2)
assert out["gap_balun_to_wire"] >= 0.5, out["gap_balun_to_wire"]

# Fitting: the assembly with its plug slides straight onto the rear end along the case axis.
moving = both.fuse(plug)
worst = 0.0
for step in range(1, 81):
    moved = moving.copy()
    moved.translate(V(0, 0, -0.5 * step))
    worst = max(worst, moved.common(case).cut(grip_zone).Volume)
out["slide_on_worst_overlap"] = round(worst, 4)
assert worst < 1e-3, worst

# Turning about the plug is blocked by the plate edge against the lug neck.
lug = case.common(Part.makeBox(60, 30, 30, V(-30, -2, p("BackFaceZ") - 30.02)))
out["skirt_to_lug"] = round(mount.distToShape(lug)[0], 2)
plate = mount.cut(Part.makeCylinder(30, 60, V(0, 0, -30)).cut(Part.makeCylinder(r - 0.5, 60, V(0, 0, -30))))
out["plate_edge_to_lug"] = round(plate.distToShape(lug)[0], 2)
assert out["skirt_to_lug"] > 0.2 and out["plate_edge_to_lug"] > 0.2, (out["skirt_to_lug"], out["plate_edge_to_lug"])

# Moxon as built, from the wire dummy (between wire centres).
wb = wire.optimalBoundingBox(True, True)
out["moxon_A_built"] = round(wb.ZLength - p("WireDiameter"), 2)
out["moxon_E_built"] = round(wb.YLength - p("WireDiameter"), 2)


def downward(shape, axis):
    """Faces that face the print bed but are not on it: bridges and overhangs."""
    lo = getattr(shape.BoundBox, axis.upper() + "Min")
    found = []
    for face in shape.Faces:
        u0, u1, v0, v1 = face.ParameterRange
        n = face.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        fb = face.BoundBox
        if getattr(n, axis) < -0.72 and getattr(fb, axis.upper() + "Min") > lo + 0.01:
            perimeter = sum(e.Length for e in face.Edges)
            found.append({"at": round(getattr(fb, axis.upper() + "Min") - lo, 2), "area": round(face.Area, 1),
                          "width": round(2 * face.Area / perimeter, 1)})
    return sorted(found, key=lambda h: -h["area"])


# The mount prints plate down (bed at its -Z face); the frame prints wire side down (-X).
out["mount_downward_faces"] = downward(mount, "z")
out["frame_downward_faces"] = downward(frame, "x")

App.closeDocument(doc.Name)
assert digest(TARGET) == before
print("CLIP_CHECK=" + json.dumps(out))
