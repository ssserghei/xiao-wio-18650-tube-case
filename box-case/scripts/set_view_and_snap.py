"""Run with freecad.exe, FreeCAD otherwise closed: colour the box document, save it with view
data (a freecadcmd save drops it), write pictures to renders/, quit.
Start it from the box-case folder (freecad.exe runs scripts without __file__).
"""
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

HERE = os.environ.get("BOX_DIR", os.getcwd())
TARGET = os.path.join(HERE, "cad", "xiao_wio_18650_box.FCStd")
RENDERS = os.path.join(HERE, "renders")
LOG = os.path.join(RENDERS, "gui.log")
V = App.Vector

STYLE = {
    "BoxBody": ((0.30, 0.50, 0.80), 0),
    "BatteryLid": ((0.95, 0.55, 0.20), 0),
    "BoardLid": ((0.95, 0.55, 0.20), 0),
    "BoardClamp": ((0.95, 0.80, 0.30), 0),
    "Battery": ((0.30, 0.70, 0.35), 0),
    "BatteryButton": ((0.30, 0.70, 0.35), 0),
    "BoardStackModel": ((0.15, 0.45, 0.30), 0),
    "NegativeContact": ((0.75, 0.75, 0.75), 0),
    "PositiveContact": ((0.75, 0.75, 0.75), 0),
    "SpringEnvelope": ((0.60, 0.35, 0.70), 0),
    "SmaBulkhead": ((0.85, 0.75, 0.30), 0),
}


def look(view, direction, up=V(0, 1, 0)):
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
        iso = (-0.6, -0.45, -0.65)
        look(active, iso)
        active.saveImage(os.path.join(RENDERS, "box_closed.png"), 1600, 1200, "White")

        # Lids slid half out, to show the decks and the dovetails.
        lids = [doc.getObjectsByLabel(n)[0] for n in ("BatteryLid", "BoardLid")]
        for lid in lids:
            lid.Placement.Base = V(0, 0, 45)
        look(active, iso)
        active.saveImage(os.path.join(RENDERS, "box_open.png"), 1600, 1200, "White")
        look(active, (-0.6, 0.45, -0.65), up=V(0, -1, 0))
        active.saveImage(os.path.join(RENDERS, "box_open_bottom.png"), 1600, 1200, "White")
        for lid in lids:
            lid.Placement.Base = V(0, 0, 0)

        # End views: antenna end (SMA) and USB end.
        look(active, (0, 0, 1))
        active.saveImage(os.path.join(RENDERS, "box_end_sma.png"), 1000, 1400, "White")
        look(active, (0, 0, -1))
        active.saveImage(os.path.join(RENDERS, "box_end_usb.png"), 1000, 1400, "White")

        # Side view through the body: body hidden, contents only.
        doc.getObjectsByLabel("BoxBody")[0].ViewObject.Transparency = 75
        look(active, (-1, 0, 0))
        active.saveImage(os.path.join(RENDERS, "box_side_xray.png"), 1600, 1100, "White")
        doc.getObjectsByLabel("BoxBody")[0].ViewObject.Transparency = 0
        look(active, iso)
        doc.save()
        log.write("saved\n")
        App.closeDocument(doc.Name)
    except Exception:
        log.write(traceback.format_exc())
    finally:
        PREFS.SetBool("UseNavigationAnimations", ANIMATE)
        log.flush()
Gui.getMainWindow().close()
