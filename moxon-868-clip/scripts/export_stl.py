"""Export the two clip parts in print orientation and check each mesh (run with freecadcmd).

Read-only for the FCStd. Writes moxon-868-clip/stl/moxon_868_clip_<part>.stl; a mesh that
stays dirty after repair is not written, so a failed run leaves the old STL in place.
"""
import json
import math
import os

import FreeCAD as App
import MeshPart

try:
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    HERE = os.getcwd()
HERE = os.environ.get("MOXON_DIR", HERE)
TARGET = os.path.join(HERE, "cad", "moxon_868_clip.FCStd")
OUT = os.path.join(HERE, "stl")

V = App.Vector
# label -> (file suffix, rotation axis, angle in degrees)
PARTS = {
    "ClipMount": ("mount", V(1, 0, 0), 0),     # plate down, skirt and channel rising
    "MoxonFrame": ("frame", V(0, 1, 0), -90),  # wire side (-X) down: the grooves open onto the bed
}


def is_clean(mesh):
    return mesh.isSolid() and not mesh.hasNonManifolds() and not mesh.hasSelfIntersections()


def repair(mesh):
    rounds = 0
    while not is_clean(mesh) and rounds < 8:
        rounds += 1
        mesh.removeDuplicatedPoints()
        mesh.removeDuplicatedFacets()
        mesh.removeNonManifolds()
        mesh.removeNonManifoldPoints()
        mesh.fixSelfIntersections()
        mesh.fixDegenerations(0.0001)
        mesh.fillupHoles(400)
        mesh.harmonizeNormals()
    return rounds


os.makedirs(OUT, exist_ok=True)
doc = App.openDocument(TARGET)
report = {}
for label, (suffix, axis, angle) in PARTS.items():
    shape = doc.getObjectsByLabel(label)[0].Shape.copy()
    if angle:
        shape.rotate(V(0, 0, 0), axis, angle)
    bb = shape.BoundBox
    shape.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    for linear, angular in ((0.02, 10), (0.03, 10), (0.05, 12), (0.015, 8)):
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=linear, AngularDeflection=math.radians(angular), Relative=False)
        rounds = repair(mesh)
        if is_clean(mesh):
            break
    assert is_clean(mesh), (label, mesh.isSolid(), mesh.hasNonManifolds(), mesh.hasSelfIntersections())
    error = abs(mesh.Volume - shape.Volume) / shape.Volume
    assert error < 0.005, (label, error)
    mesh.write(os.path.join(OUT, "moxon_868_clip_%s.stl" % suffix))
    b = mesh.BoundBox
    report[suffix] = {"facets": mesh.CountFacets, "size": [round(b.XLength, 1), round(b.YLength, 1), round(b.ZLength, 1)],
                      "volume_error_pct": round(error * 100, 3), "repair_rounds": rounds, "deflection": linear}
App.closeDocument(doc.Name)
print("EXPORT_CHECK=" + json.dumps(report))
