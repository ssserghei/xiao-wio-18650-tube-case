"""Run with freecad.exe, FreeCAD otherwise closed: colour the clip document, save it with
view data (a freecadcmd save drops it), write pictures to renders/, quit.
Start it from the moxon-868-clip folder (freecad.exe runs scripts without __file__).
"""
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import Part

HERE = os.environ.get("MOXON_DIR", os.getcwd())
TARGET = os.path.join(HERE, "cad", "moxon_868_clip.FCStd")
RENDERS = os.path.join(HERE, "renders")
LOG = os.path.join(RENDERS, "gui.log")
V = App.Vector

STYLE = {
    "ClipMount": ((0.20, 0.55, 0.85), 0),
    "MoxonFrame": ((0.95, 0.60, 0.15), 0),
    "MoxonWire": ((0.80, 0.45, 0.20), 0),
    "Coax": ((0.10, 0.10, 0.10), 0),
    "Balun": ((0.70, 0.70, 0.72), 0),
    "SmaPlug": ((0.85, 0.75, 0.30), 0),
    "CaseEnd": ((0.75, 0.82, 0.90), 0),
}


def look(view, direction, up=V(0, 0, -1)):
    """Orthographic camera looking along direction, with the antenna end (-Z) up."""
    back = V(*direction).normalize() * -1
    y = (up - back * up.dot(back)).normalize()
    x = y.cross(back)
    m = App.Matrix(x.x, y.x, back.x, 0, x.y, y.y, back.y, 0, x.z, y.z, back.z, 0, 0, 0, 0, 1)
    view.setCameraOrientation(App.Rotation(m).Q)
    Gui.updateGui()
    view.fitAll()
    for _ in range(3):
        Gui.updateGui()


os.makedirs(RENDERS, exist_ok=True)
# Camera animations would leave the pictures mid-turn; switch them off for this run only.
PREFS = App.ParamGet("User parameter:BaseApp/Preferences/View")
ANIMATE = PREFS.GetBool("UseNavigationAnimations", True)
PREFS.SetBool("UseNavigationAnimations", False)
with open(LOG, "w", encoding="utf-8") as log:
    try:
        doc = App.openDocument(TARGET)
        for obj in doc.Objects:
            view = getattr(obj, "ViewObject", None)
            if view is None or obj.TypeId == "Spreadsheet::Sheet":
                continue
            style = STYLE.get(obj.Label)
            view.Visibility = style is not None
            if style:
                view.ShapeColor = style[0]
                view.Transparency = style[1]
                view.DisplayMode = "Flat Lines"
        Gui.updateGui()
        active = Gui.activeDocument().activeView()
        active.setCameraType("Orthographic")
        for name, d in (("iso", (-0.55, -0.6, 0.45)), ("cable_side", (-1, 0, 0)), ("wire_side", (1, 0, 0))):
            look(active, d)
            active.saveImage(os.path.join(RENDERS, "clip_%s.png" % name), 1200, 1600, "White")

        # Close-ups of the mount on the rear end: without the frame, then without the plug too.
        for label in ("MoxonFrame", "MoxonWire", "Coax", "Balun"):
            doc.getObjectsByLabel(label)[0].ViewObject.Visibility = False
        for name, d in (("mount", (-0.55, -0.6, 0.45)), ("mount_top", (0.0, 0.0, 1.0))):
            look(active, d, up=V(0, 1, 0) if name == "mount_top" else V(0, 0, -1))
            active.saveImage(os.path.join(RENDERS, "clip_%s.png" % name), 1400, 1400, "White")
        for label in ("MoxonFrame", "MoxonWire", "Coax", "Balun"):
            doc.getObjectsByLabel(label)[0].ViewObject.Visibility = True
        # Close-ups of the feed: temporary cut-outs, removed before saving.
        wire_bb = doc.getObjectsByLabel("MoxonWire")[0].Shape.BoundBox
        y_drv, z_mid = wire_bb.YMin + 0.75, wire_bb.Center.z
        window = Part.makeBox(30, 26, 22, V(-15, y_drv - 4, z_mid - 11))
        temps = []
        for label in ("MoxonFrame", "MoxonWire", "Coax", "Balun"):
            src = doc.getObjectsByLabel(label)[0]
            temp = doc.addObject("Part::Feature", "Snap" + label)
            temp.Shape = src.Shape.common(window)
            temp.ViewObject.ShapeColor = STYLE[label][0]
            temp.ViewObject.DisplayMode = "Flat Lines"
            temps.append(temp)
        shown = [o for o in doc.Objects if getattr(o, "ViewObject", None) is not None and o not in temps
                 and o.TypeId != "Spreadsheet::Sheet" and o.ViewObject.Visibility]
        for o in shown:
            o.ViewObject.Visibility = False
        for name, d in (("feed_top", (-0.75, 0.35, 0.55)), ("feed_wire_side", (0.75, 0.35, 0.55))):
            look(active, d)
            active.saveImage(os.path.join(RENDERS, "clip_%s.png" % name), 1400, 1400, "White")
        for temp in temps:
            doc.removeObject(temp.Name)
        for o in shown:
            o.ViewObject.Visibility = True
        look(active, (-0.55, -0.6, 0.45))
        doc.save()
        log.write("saved\n")
        # Close without the "unsaved changes" prompt: the view marks the document touched again.
        App.closeDocument(doc.Name)
    except Exception:
        log.write(traceback.format_exc())
    finally:
        PREFS.SetBool("UseNavigationAnimations", ANIMATE)
        log.flush()
Gui.getMainWindow().close()
