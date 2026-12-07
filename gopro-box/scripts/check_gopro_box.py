"""Read-only check of xiao_wio_gopro_box.FCStd (run with freecadcmd; passed only if GOPRO_CHECK= prints).

Geometry against envelope dummies only: not a physical fit. The GoPro buckle is checked for
printability and clearances only; its fit in a real base is to be tried.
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
HERE = os.environ.get("GOPRO_DIR", HERE)
TARGET = os.environ.get("GOPRO_TARGET", os.path.join(HERE, "cad", "xiao_wio_gopro_box.FCStd"))
V = App.Vector


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def overlap(a, b):
    return a.common(b).Volume


def moved(shape, vec):
    s = shape.copy()
    s.translate(vec)
    return s


def bbox_solid(points):
    xs, ys, zs = [q.x for q in points], [q.y for q in points], [q.z for q in points]
    size = [max(max(a) - min(a), 0.01) for a in (xs, ys, zs)]
    return Part.makeBox(size[0], size[1], size[2], V(min(xs), min(ys), min(zs)))


def boxes_for(solid, x_mid):
    """Bounding box of a mesh solid; a wide part with a narrow nose (board + USB shell) gets two boxes."""
    pts = [v.Point for v in solid.Vertexes]
    wide = [q for q in pts if abs(q.x - x_mid) > 5]
    if not wide:
        return [bbox_solid(pts)]
    z_cut = max(q.z for q in wide)
    nose = [q for q in pts if q.z > z_cut + 1e-6]
    if not nose:
        return [bbox_solid(pts)]
    return [bbox_solid([q for q in pts if q.z <= z_cut + 1e-6]), bbox_solid(nose + [V(q.x, q.y, z_cut) for q in nose])]


before = digest(TARGET)
doc = App.openDocument(TARGET)
get = lambda label: doc.getObjectsByLabel(label)[0].Shape
sheet = doc.getObjectsByLabel("Parameters")[0]
p = lambda name: float(getattr(sheet.get(name), "Value", sheet.get(name)))
out = {}

parts = {n: get(n) for n in ("Shell", "Lid", "GoProPlate", "GoProFingers", "Sleeve17350")}
for n, s in parts.items():
    assert s.isValid() and len(s.Solids) == 1, (n, s.isValid(), len(s.Solids))
    out[n + "_cm3"] = round(s.Volume / 1000, 2)
shell, lid = parts["Shell"], parts["Lid"]
bb = shell.fuse(lid).BoundBox
out["box_mm"] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
out["with_gopro_plate_height"] = round(bb.YMax - parts["GoProPlate"].BoundBox.YMin, 1)

stack = get("BoardStackModel")
x_mid = stack.BoundBox.Center.x
stack_boxes = Part.makeCompound([b for s in stack.Solids for b in boxes_for(s, x_mid)])
dummies = {n: get(n) for n in ("Battery", "SmaBulkhead", "USBConnector", "USBPlug")}
dummies["BoardStack"] = stack_boxes

pairs = (("Shell", "Lid"), ("Lid", "GoProPlate"), ("Lid", "GoProFingers"), ("Shell", "GoProPlate"), ("Shell", "GoProFingers"),
         ("Shell", "Sleeve17350"), ("Lid", "Sleeve17350"))
for a, b in pairs:
    vol = overlap(parts[a], parts[b])
    out["overlap_%s_%s" % (a, b)] = round(vol, 3)
    assert vol < 1e-3, (a, b, vol)
bad = {}
for a in ("Shell", "Lid", "GoProPlate", "GoProFingers", "Sleeve17350"):
    for b, d in dummies.items():
        if a == "Sleeve17350" and b == "Battery":
            continue
        vol = sum(overlap(parts[a], s) for s in d.Solids) if b == "BoardStack" else overlap(parts[a], d)
        if vol > 1e-3:
            bad["%s_%s" % (a, b)] = round(vol, 3)
assert not bad, bad

# GoPro hardware dummies: the plate sits in its base, the fingers in the buckle, the buckle in its base.
gp = {n: get(n) for n in ("GoProBase", "GoProBuckle", "GoProThumbscrew", "GoProBaseFingers")}
for a, b in (("GoProPlate", "GoProBase"), ("GoProFingers", "GoProBuckle"), ("GoProFingers", "GoProThumbscrew"),
             ("Lid", "GoProBase"), ("Lid", "GoProBuckle"), ("Lid", "GoProThumbscrew")):
    vol = overlap(parts[a], gp[b])
    assert vol < 1e-3, (a, b, vol)
for a, b in (("GoProBuckle", "GoProBaseFingers"), ("GoProBuckle", "GoProThumbscrew")):
    vol = overlap(gp[a], gp[b])
    assert vol < 1e-3, (a, b, vol)
out["gap_plate_to_base"] = round(parts["GoProPlate"].distToShape(gp["GoProBase"])[0], 2)
out["gap_fingers_to_buckle"] = round(parts["GoProFingers"].distToShape(gp["GoProBuckle"])[0], 2)

# Assembly, lid open side up: the stack goes in InsertSlide back from its place, then slides
# forward into the USB hole; the cell goes in from above; the shell comes down over both.
slide = p("InsertSlide")
stack_parts = list(stack_boxes.Solids)
worst_stack = 0.0
for k in range(0, 30):
    worst_stack = max(worst_stack, sum(overlap(moved(s, V(0, 1.0 * k, -slide)), lid) for s in stack_parts))
for k in range(0, 11):
    worst_stack = max(worst_stack, sum(overlap(moved(s, V(0, 0, -slide * k / 10.0)), lid) for s in stack_parts))
worst_cell = max(overlap(moved(get("Battery"), V(0, 1.0 * k, 0)), lid) for k in range(1, 30))
contents = Part.makeCompound(stack_parts + [get("Battery")])
worst_shell = max(overlap(moved(shell, V(0, 1.0 * k, 0)), contents) for k in range(1, 30))
out["stack_in_worst"] = round(worst_stack, 4)
out["cell_in_worst"] = round(worst_cell, 4)
out["shell_on_worst"] = round(worst_shell, 4)
assert worst_shell < 1e-3, worst_shell
assert worst_stack < 1e-3 and worst_cell < 1e-3, (worst_stack, worst_cell)

# Screws: a 3 mm rod up each post axis must not touch anything inside.
def insert_circle(e):
    try:
        curve = e.Curve
    except Exception:
        return None
    if curve.__class__.__name__ == "Circle" and abs(curve.Radius - p("InsertHole") / 2.0) < 1e-6 and abs(curve.Axis.y) > 0.99:
        return curve.Center.x, curve.Center.z
    return None


posts = [c for c in (insert_circle(e) for e in shell.Edges) if c]
posts = sorted(set((round(x, 2), round(z, 2)) for x, z in posts))
out["posts"] = posts
for x, z in posts:
    rod = Part.makeCylinder(1.5, 30, V(x, -5, z), V(0, 1, 0))
    for b, d in dummies.items():
        vol = sum(overlap(rod, s) for s in d.Solids) if b == "BoardStack" else overlap(rod, d)
        assert vol < 1e-3, ("screw", x, z, b, vol)
out["gap_stack_to_shell"] = round(stack_boxes.distToShape(shell)[0], 2)
out["gap_stack_to_lid"] = round(stack_boxes.distToShape(lid)[0], 2)
out["gap_cell_to_box"] = round(min(get("Battery").distToShape(s)[0] for s in (shell, lid)), 2)
out["sma_nut_to_post"] = round(get("SmaBulkhead").distToShape(Part.makeCompound([shell.common(Part.makeCylinder(p("PostDiameter") / 2.0 + 0.01, 60, V(x, -5, z), V(0, 1, 0))) for x, z in posts]))[0], 2)


def downward(shape, axis, top=False):
    """Faces that face the bed in print orientation but are not on it."""
    lo = getattr(shape.BoundBox, axis.upper() + ("Max" if top else "Min"))
    found = []
    for face in shape.Faces:
        u0, u1, v0, v1 = face.ParameterRange
        n = face.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        level = getattr(face.BoundBox, axis.upper() + ("Max" if top else "Min"))
        if (getattr(n, axis) > 0.72 if top else getattr(n, axis) < -0.72) and abs(level - lo) > 0.01:
            perimeter = sum(e.Length for e in face.Edges)
            found.append({"at": round(abs(level - lo), 2), "area": round(face.Area, 1), "width": round(2 * face.Area / perimeter, 1)})
    return sorted(found, key=lambda h: -h["area"])


# Shell prints ceiling down, lid floor down, the GoPro plate standing on its Z = 0 end, the
# fingers plate on its top face (fingers up).
out["shell_downward"] = downward(shell, "y", top=True)
out["lid_downward"] = downward(lid, "y")
out["gopro_plate_downward"] = downward(parts["GoProPlate"], "z")
out["fingers_plate_downward"] = downward(parts["GoProFingers"], "y", top=True)

App.closeDocument(doc.Name)
assert digest(TARGET) == before
print("GOPRO_CHECK=" + json.dumps(out))
