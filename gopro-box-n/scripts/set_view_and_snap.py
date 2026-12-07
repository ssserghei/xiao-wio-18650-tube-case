"""Run with freecad.exe, FreeCAD otherwise closed: colour the document, save it with view data,
write pictures to renders/, quit. Start it from the gopro-box-n folder.
"""
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

HERE = os.environ.get("GOPRO_DIR", os.getcwd())
TARGET = os.path.join(HERE, "cad", "xiao_wio_gopro_box_n.FCStd")
RENDERS = os.path.join(HERE, "renders")
LOG = os.path.join(RENDERS, "gui.log")
V = App.Vector

STYLE = {
    "Shell": (0.30, 0.50, 0.80),
    "Lid": (0.95, 0.55, 0.20),
    "GoProPlate": (0.20, 0.20, 0.22),
    "GoProFingers": (0.20, 0.20, 0.22),
    "Sleeve17350": (0.95, 0.80, 0.30),
    "Battery": (0.30, 0.70, 0.35),
    "BoardStackModel": (0.15, 0.45, 0.30),
    "NBulkhead": (0.80, 0.80, 0.82),
}
DEFAULT_SHOWN = ("Shell", "Lid", "GoProPlate")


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


def show(doc, labels):
    for obj in doc.Objects:
        if obj.Label in STYLE:
            obj.ViewObject.Visibility = obj.Label in labels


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
            if obj.Label in STYLE:
                view.ShapeColor = STYLE[obj.Label]
                view.DisplayMode = "Flat Lines"
            view.Visibility = obj.Label in DEFAULT_SHOWN
        active = Gui.activeDocument().activeView()
        active.setCameraType("Orthographic")
        get = lambda n: doc.getObjectsByLabel(n)[0]

        look(active, (-0.6, -0.5, -0.62))
        active.saveImage(os.path.join(RENDERS, "gopro_box_usb_end.png"), 1500, 1200, "White")
        look(active, (0.6, 0.45, 0.62))
        active.saveImage(os.path.join(RENDERS, "gopro_box_buckle.png"), 1500, 1200, "White")

        # Exploded: shell up, plate down.
        get("Shell").Placement.Base = V(0, 25, 0)
        get("NBulkhead").Placement.Base = V(0, 25, 0)
        get("GoProPlate").Placement.Base = V(0, -18, 0)
        show(doc, ("Shell", "Lid", "GoProPlate", "Battery", "BoardStackModel", "NBulkhead"))
        look(active, (-0.6, 0.35, -0.7))
        active.saveImage(os.path.join(RENDERS, "gopro_box_exploded.png"), 1500, 1500, "White")
        get("Shell").Placement.Base = V(0, 0, 0)
        get("NBulkhead").Placement.Base = V(0, 0, 0)
        get("GoProPlate").Placement.Base = V(0, 0, 0)

        # Inside, from above, shell hidden.
        show(doc, ("Lid", "Battery", "BoardStackModel", "NBulkhead"))
        look(active, (0, -1, 0), up=V(0, 0, 1))
        active.saveImage(os.path.join(RENDERS, "gopro_box_inside.png"), 1300, 1500, "White")

        # Fingers variant.
        show(doc, ("Shell", "Lid", "GoProFingers"))
        look(active, (0.6, 0.45, 0.62))
        active.saveImage(os.path.join(RENDERS, "gopro_box_fingers.png"), 1500, 1200, "White")
        # Lid with the boards and the cell in it, shell off, from above.
        show(doc, ("Lid", "Battery", "BoardStackModel", "NBulkhead"))
        look(active, (-0.55, -0.6, -0.6))
        active.saveImage(os.path.join(RENDERS, "gopro_box_lid_loaded.png"), 1500, 1200, "White")

        # N end: the bulkhead in the rear wall.
        show(doc, ("Shell", "Lid", "NBulkhead"))
        look(active, (0.45, -0.35, 0.82))
        active.saveImage(os.path.join(RENDERS, "gopro_box_n_end.png"), 1300, 1300, "White")
        # Fingers plate alone, from its lid side: the tape pocket.
        show(doc, ("GoProFingers",))
        look(active, (0.35, -0.85, 0.4), up=V(0, 0, 1))
        active.saveImage(os.path.join(RENDERS, "gopro_fingers_tape_side.png"), 1300, 1300, "White")
        look(active, (-0.7, 0.5, 0.5))
        active.saveImage(os.path.join(RENDERS, "gopro_fingers.png"), 1300, 1300, "White")

        show(doc, DEFAULT_SHOWN)
        look(active, (-0.6, -0.5, -0.62))
        doc.save()
        log.write("saved\n")
        App.closeDocument(doc.Name)
    except Exception:
        log.write(traceback.format_exc())
    finally:
        PREFS.SetBool("UseNavigationAnimations", ANIMATE)
        log.flush()
Gui.getMainWindow().close()
