"""Read-only check of xiao_wio_18650_box.FCStd (run with freecadcmd; passed only if BOX_CHECK= prints).

Geometry against envelope dummies only: not a physical fit.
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
HERE = os.environ.get("BOX_DIR", HERE)
TARGET = os.environ.get("BOX_TARGET", os.path.join(HERE, "cad", "xiao_wio_18650_box.FCStd"))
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


before = digest(TARGET)
doc = App.openDocument(TARGET)
get = lambda label: doc.getObjectsByLabel(label)[0].Shape
sheet = doc.getObjectsByLabel("Parameters")[0]
p = lambda name: float(getattr(sheet.get(name), "Value", sheet.get(name)))
out = {}

parts = {name: get(name) for name in ("BoxBody", "BatteryLid", "BoardLid", "BoardClamp")}
for name, shape in parts.items():
    assert shape.isValid() and len(shape.Solids) == 1, (name, shape.isValid(), len(shape.Solids))
    out[name + "_cm3"] = round(shape.Volume / 1000, 2)
body = parts["BoxBody"]
bb = body.BoundBox
out["outside_mm"] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
out["mass_g_solid_petg"] = round(sum(s.Volume for s in parts.values()) / 1000 * 1.27, 1)

# The board stack model has invalid solids: use their bounding boxes.
stack = get("BoardStackModel")
def bbox_solid(points):
    xs, ys, zs = [q.x for q in points], [q.y for q in points], [q.z for q in points]
    size = [max(max(a) - min(a), 0.01) for a in (xs, ys, zs)]
    return Part.makeBox(size[0], size[1], size[2], V(min(xs), min(ys), min(zs)))


def boxes_for(solid):
    """Bounding box of a mesh solid; a wide part with a narrow nose (board + USB shell) gets two boxes:
    full width up to the last vertex with |x| > 5, then the narrow rest."""
    pts = [v.Point for v in solid.Vertexes]
    wide = [q for q in pts if abs(q.x) > 5]
    if not wide:
        return [bbox_solid(pts)]
    z_cut = max(q.z for q in wide)
    nose = [q for q in pts if q.z > z_cut + 1e-6]
    if not nose:
        return [bbox_solid(pts)]
    lower = [q for q in pts if q.z <= z_cut + 1e-6]
    first = bbox_solid(lower)
    second = bbox_solid(nose + [V(q.x, q.y, z_cut) for q in nose])
    return [first, second]


stack_boxes = Part.makeCompound([b for s in stack.Solids for b in boxes_for(s)])
dummies = {name: get(name) for name in ("Battery", "BatteryButton", "NegativeContact", "SpringEnvelope", "PositiveContact",
                                        "SmaBulkhead", "USBConnector", "USBPlug")}
dummies["BoardStack"] = stack_boxes

names = list(parts)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        vol = overlap(parts[a], parts[b])
        out["overlap_%s_%s" % (a, b)] = round(vol, 3)
        assert vol < 1e-3, (a, b, vol)
for a, shape in parts.items():
    for b, dummy in dummies.items():
        vol = sum(overlap(shape, s) for s in dummy.Solids) if b == "BoardStack" else overlap(shape, dummy)
        if vol > 1e-3:
            out.setdefault("overlaps", {})["%s_%s" % (a, b)] = round(vol, 3)
assert "overlaps" not in out, out.get("overlaps")

# Lids slide out towards the USB end. The latch pins interfere by design (they click past the
# groove), so the sweep uses each lid with its pins removed.
L = bb.ZMax
for name in ("BatteryLid", "BoardLid"):
    lid = parts[name]
    worst = 0.0
    zl = L - p("LatchFromEnd")
    trim = lid.cut(Part.makeBox(60, 80, 3.0, V(-30, -10, zl - 1.5)))
    for step in range(1, 41):
        worst = max(worst, overlap(moved(trim, V(0, 0, 2.0 * step)), body))
    out[name + "_slide_worst"] = round(worst, 4)
    assert worst < 1e-3, (name, worst)
    # Shut, each latch pin must sit in its dimple, clear of the body.
    out[name + "_latch_overlap_shut"] = round(overlap(lid, body), 4)
    assert out[name + "_latch_overlap_shut"] < 1e-3

# The battery lifts straight out of its deck once the lid is off.
cell = get("Battery").fuse(get("BatteryButton"))
lid_off = body
worst = max(overlap(moved(cell, V(0, 1.0 * s, 0)), lid_off) for s in range(1, 25))
out["battery_lift_out_worst"] = round(worst, 4)
assert worst < 1e-3, worst

# The stack drops out of the lower deck once the board lid and clamp are off; the clamp drops out too.
worst = 0.0
for s in range(1, 31):
    v = V(0, -1.0 * s, 0)
    worst = max(worst, sum(overlap(moved(sol, v), body) for sol in stack_boxes.Solids))
out["stack_drop_out_worst"] = round(worst, 4)
assert worst < 1e-3, worst
worst = max(overlap(moved(parts["BoardClamp"], V(0, -1.0 * s, 0)), body) for s in range(1, 15))
out["clamp_drop_out_worst"] = round(worst, 4)
assert worst < 1e-3, worst

# Clearances the eye cannot judge.
out["gap_stack_to_body"] = round(stack_boxes.distToShape(body)[0], 2)
out["gap_clamp_to_wio"] = round(parts["BoardClamp"].distToShape(stack_boxes)[0], 2)
out["gap_battery_to_body"] = round(cell.distToShape(body)[0], 2)
out["gap_usb_plug_to_box"] = round(min(get("USBPlug").distToShape(s)[0] for s in (body, parts["BoardLid"])), 2)


def downward(shape, axis, flip=False):
    """Faces that face the bed in print orientation but are not on it."""
    sign = -1 if not flip else 1
    lo = getattr(shape.BoundBox, axis.upper() + ("Max" if flip else "Min"))
    found = []
    for face in shape.Faces:
        u0, u1, v0, v1 = face.ParameterRange
        n = face.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        level = getattr(face.BoundBox, axis.upper() + ("Max" if flip else "Min"))
        if sign * getattr(n, axis) > 0.72 and abs(level - lo) > 0.01:
            perimeter = sum(e.Length for e in face.Edges)
            found.append({"at": round(abs(level - lo), 2), "area": round(face.Area, 1), "width": round(2 * face.Area / perimeter, 1)})
    return sorted(found, key=lambda h: -h["area"])


# Body prints standing on its antenna end (-Z down). Lids print outer face down.
out["body_downward_faces"] = downward(body, "z")
out["battery_lid_downward_faces"] = downward(parts["BatteryLid"], "y", flip=True)
out["board_lid_downward_faces"] = downward(parts["BoardLid"], "y")
out["clamp_downward_faces"] = downward(parts["BoardClamp"], "y")

App.closeDocument(doc.Name)
assert digest(TARGET) == before
print("BOX_CHECK=" + json.dumps(out))
