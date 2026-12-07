"""Build or rebuild the two-deck box case (run with freecadcmd).

A flat box instead of the tube: the 18650 lies in the upper deck, the XIAO + Wio-SX1262
stack in the lower deck, a divider between them. Each deck closes with a dovetail lid that
slides out towards the USB end and clicks shut on a sprung edge strip.

Coordinates: X across (width), Y up (the battery deck is on top), Z along the box from the
antenna (SMA) end, Z = 0, to the USB end, Z = L.

Creates box-case/cad/xiao_wio_18650_box.FCStd on the first run. Later runs read the
`Parameters` sheet in that document and rebuild every shape. The tube case document is only
read, for the board stack model.
"""
import math
import os

import FreeCAD as App
import Part

try:
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    HERE = os.getcwd()
HERE = os.environ.get("BOX_DIR", HERE)
REPO = os.path.dirname(HERE)
TARGET = os.environ.get("BOX_TARGET", os.path.join(HERE, "cad", "xiao_wio_18650_box.FCStd"))
CASE = os.path.join(REPO, "cad", "xiao_wio_18650_tube_case.FCStd")

V = App.Vector

DEFAULTS = [
    ("Battery and contacts (measured, as in the tube case)", None),
    ("BatteryDiameter", 18.6), ("BatteryLength", 69.3), ("BatteryButtonHeight", 1.32), ("BatteryButtonDiameter", 8.0),
    ("BatteryClearance", 0.3), ("BatteryEndClearance", 0.3), ("SpringWorkingHeight", 2.5), ("SpringDiameter", 5.7),
    ("ContactPlateWidth", 13.0), ("NegativePlateHeight", 10.0), ("NegativePlateThickness", 0.3),
    ("PositivePlateHeight", 12.1), ("PositivePlateThickness", 0.35), ("PositiveButtonHeight", 0.73),
    ("ContactPocketClearance", 0.2), ("ContactTabPassWidth", 4.5), ("ContactTabPassThickness", 2.6),
    ("GuardWindowDiameter", 9.5),
    ("Board stack (tube case model)", None),
    ("BoardWidth", 18.0), ("BoardClearance", 0.3), ("StackHeight", 16.65), ("PinLength", 4.35),
    ("PinRowOffsetX", 7.62), ("USBCenterAboveWio", 15.0), ("USBTipInset", 1.0),
    ("ReceptacleWidth", 9.0), ("ReceptacleHeight", 3.3), ("USBPlugWidth", 12.5), ("USBPlugHeight", 6.5),
    ("USBPlugClearance", 0.4), ("StackTopGap", 0.1), ("PinFloorGap", 0.5),
    ("Box", None),
    ("SideWall", 2.2), ("EndWall", 2.0), ("Divider", 1.6), ("BatteryTopGap", 0.5),
    ("LidThickness", 2.0), ("LidEngage", 1.0), ("LidClearance", 0.15), ("LidEndGap", 0.2),
    ("LatchSlitWidth", 0.8), ("LatchStripWidth", 2.4), ("LatchLength", 16.0), ("LatchBump", 0.4), ("LatchFromEnd", 4.0),
    ("GripRidgeHeight", 0.6),
    ("SmaHoleDiameter", 6.6), ("SmaThreadLength", 11.0), ("SmaNutDiameter", 9.6), ("SmaNutDepth", 3.0),
    ("ClampBar", 2.4), ("ClampSeat", 0.8), ("ClampRailInner", 8.1), ("WioRearFromTip", 22.85), ("WioFrontFromTip", 1.35),
]


def sheet_values(doc):
    found = doc.getObjectsByLabel("Parameters")
    if found:
        sheet = found[0]
    else:
        sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
        sheet.Label = "Parameters"
        for row, (name, value) in enumerate(DEFAULTS, start=1):
            sheet.set("A%d" % row, name)
            if value is not None:
                sheet.set("B%d" % row, str(value))
                sheet.setAlias("B%d" % row, name)
        doc.recompute()
    row = 1
    while sheet.getContents("A%d" % row):
        row += 1
    for name, value in DEFAULTS:
        if value is not None and not sheet.getCellFromAlias(name):
            sheet.set("A%d" % row, name)
            sheet.set("B%d" % row, str(value))
            sheet.setAlias("B%d" % row, name)
            row += 1
    doc.recompute()
    values = {}
    for name, value in DEFAULTS:
        if value is not None:
            got = sheet.get(name)
            values[name] = float(getattr(got, "Value", got))
    return values


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def prism_xy(points, z0, z1):
    """Prism along Z from a polygon given as (x, y) points."""
    pts = [V(x, y, z0) for x, y in points]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, z1 - z0))


def layout(p):
    g = {}
    w_in = max(p["BatteryDiameter"] + 2 * p["BatteryClearance"], p["BoardWidth"] + 2 * p["BoardClearance"])
    g["w_in"] = w_in
    g["W"] = w_in + 2 * p["SideWall"]
    t = p["LidThickness"]
    # Lower deck: pins hang PinFloorGap above the lid, the stack top sits StackTopGap under the divider.
    g["y_elec0"] = t
    g["y_wio"] = t + p["PinFloorGap"] + p["PinLength"]
    g["y_div0"] = g["y_wio"] + p["StackHeight"] + p["StackTopGap"]
    g["y_div1"] = g["y_div0"] + p["Divider"]
    g["y_bat_axis"] = g["y_div1"] + p["BatteryDiameter"] / 2.0
    g["y_bat1"] = g["y_div1"] + p["BatteryDiameter"] + p["BatteryTopGap"]
    g["H"] = g["y_bat1"] + t
    # Battery chain along Z, from the antenna end wall.
    e = p["EndWall"]
    g["z_neg_face"] = e
    g["z_bat0"] = e + p["SpringWorkingHeight"]
    body = p["BatteryLength"] - p["BatteryButtonHeight"]
    g["z_shoulder"] = g["z_bat0"] + body
    g["z_tip"] = g["z_bat0"] + p["BatteryLength"]
    g["z_guard0"] = g["z_shoulder"] + p["BatteryEndClearance"]
    g["z_plate0"] = g["z_tip"] + p["PositiveButtonHeight"]
    g["z_plate1"] = g["z_plate0"] + p["PositivePlateThickness"] + p["ContactPocketClearance"]
    g["L"] = g["z_plate1"] + 1.6
    g["z_usb_tip"] = g["L"] - p["USBTipInset"]
    g["y_usb"] = g["y_wio"] + p["USBCenterAboveWio"]
    return g


def dovetail(p, g, y_face, inward, extra=0.0):
    """Cross-section of a lid or its groove. y_face: outer face; inward: +1 lid on the bottom, -1 on top."""
    t, e = p["LidThickness"], p["LidEngage"]
    half_out = g["w_in"] / 2.0 + extra
    half_in = g["w_in"] / 2.0 + e + extra
    y_in = y_face + inward * (t + extra)
    y_out = y_face - inward * extra
    return [(-half_out, y_out), (half_out, y_out), (half_in, y_in), (-half_in, y_in)]


def build_body(p, g):
    W, H, L, w_in = g["W"], g["H"], g["L"], g["w_in"]
    xi = w_in / 2.0
    e = p["EndWall"]
    body = box(-W / 2, W / 2, 0, H, 0, L)
    # Decks, open at top and bottom for the lids.
    body = body.cut(box(-xi, xi, -1, g["y_div0"], e, L - e))
    body = body.cut(box(-xi, xi, g["y_div1"], H + 1, e, g["z_guard0"]))
    # Dovetail grooves for both lids, open at the USB end.
    c = p["LidClearance"]
    for y_face, inward in ((H, -1), (0, 1)):
        body = body.cut(prism_xy(dovetail(p, g, y_face, inward, c), e - c, L + 1))
    # Battery deck USB end: guard wall with a window narrower than the cell, the plus plate slot
    # behind it, open from above, and the backing wall.
    yb = g["y_bat_axis"]
    window = Part.makeCylinder(p["GuardWindowDiameter"] / 2.0, g["z_plate0"] - g["z_guard0"] + 0.02,
                               V(0, yb, g["z_guard0"] - 0.01), V(0, 0, 1))
    body = body.cut(window)
    # The window is open upwards so the button lifts out with the cell.
    gw = p["GuardWindowDiameter"] / 2.0
    body = body.cut(box(-gw, gw, yb, H + 1, g["z_guard0"] - 0.01, g["z_plate0"] + 0.01))
    slot_w = p["ContactPlateWidth"] / 2.0 + p["ContactPocketClearance"]
    body = body.cut(box(-slot_w, slot_w, yb - p["PositivePlateHeight"] / 2 - 0.3, H + 1, g["z_plate0"], g["z_plate1"]))
    # Negative plate recess in the antenna end wall, and the tab passes through the divider.
    rec_w = p["ContactPlateWidth"] / 2.0 + p["ContactPocketClearance"]
    rec_h = p["NegativePlateHeight"] / 2.0 + p["ContactPocketClearance"]
    body = body.cut(box(-rec_w, rec_w, yb - rec_h, yb + rec_h, e - p["NegativePlateThickness"] - 0.1, e + 0.01))
    tw, tt = p["ContactTabPassWidth"] / 2.0, p["ContactTabPassThickness"]
    body = body.cut(box(-tw, tw, g["y_div0"] - 1, g["y_div1"] + 1, e, e + tt))
    body = body.cut(box(-tw, tw, g["y_div0"] - 1, g["y_div1"] + 1, g["z_plate0"] - tt + 0.35, g["z_plate0"] + 0.35))
    # SMA bulkhead through the antenna end wall, centred on the lower deck.
    y_sma = (g["y_elec0"] + g["y_div0"]) / 2.0
    body = body.cut(Part.makeCylinder(p["SmaHoleDiameter"] / 2.0, e + 2, V(0, y_sma, -1), V(0, 0, 1)))
    # USB-C: receptacle-sized in the inner half of the wall, plug-sized in the outer half; the
    # slot is open downwards so the stack drops in from below; the lid's end block closes it.
    rw = p["ReceptacleWidth"] / 2.0 + p["USBPlugClearance"]
    rh = p["ReceptacleHeight"] / 2.0 + p["USBPlugClearance"]
    pw = p["USBPlugWidth"] / 2.0 + p["USBPlugClearance"]
    ph = p["USBPlugHeight"] / 2.0 + p["USBPlugClearance"]
    yu = g["y_usb"]
    body = body.cut(box(-rw, rw, -1, yu + rh, L - e - 0.01, L + 1))
    body = body.cut(box(-pw, pw, yu - ph, yu + ph, g["z_usb_tip"], L + 1))
    # Lid latch dimples in the grooves, under each lid's sprung strip.
    zl = L - p["LatchFromEnd"]
    for y_face, inward in ((H, -1), (0, 1)):
        for sx in (-1, 1):
            dimple = Part.makeCylinder(0.9, p["LidThickness"] + 0.4,
                                       V(latch_x(p, g, sx) + sx * c, y_face - inward * 0.2, zl), V(0, inward, 0))
            body = body.cut(dimple)
    # Seats for the board clamp's cross bars: pockets in the side walls, open downwards.
    for z0, z1 in clamp_bars(p, g):
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (xi - 0.1), sx * (xi + p["ClampSeat"])))
            body = body.cut(box(x0, x1, -1, g["y_wio"] - 0.05, z0 - 0.15, z1 + 0.15))
    return body.removeSplitter()


def latch_x(p, g, sx):
    """Axis of the latch bump: a 0.8 mm pin standing LatchBump proud of the dovetail's sloping face."""
    return sx * (g["w_in"] / 2.0 + p["LidEngage"] / 2.0 + p["LatchBump"] - 0.8)


def clamp_bars(p, g):
    """Z ranges of the clamp's cross bars, under the free ends of the Wio board (no pins there)."""
    z_rear = g["z_usb_tip"] - p["WioRearFromTip"]
    z_front = g["z_usb_tip"] - p["WioFrontFromTip"]
    bar = p["ClampBar"]
    return ((z_rear + 0.2, z_rear + 0.2 + bar), (z_front - 0.2 - bar, z_front - 0.2))


def build_lid(p, g, top):
    """Lid in place: top=True for the battery deck."""
    H, L, e = g["H"], g["L"], p["EndWall"]
    y_face, inward = (H, -1) if top else (0, 1)
    z0 = e + p["LidEndGap"]
    lid = prism_xy(dovetail(p, g, y_face, inward), z0, L)
    # Sprung edge strips with a bump each: slits open at the USB end.
    half = g["w_in"] / 2.0
    sw, sl = p["LatchSlitWidth"], p["LatchLength"]
    x_slit = half - p["LatchStripWidth"]
    for sx in (-1, 1):
        x0, x1 = sorted((sx * x_slit, sx * (x_slit - sw)))
        lid = lid.cut(box(x0, x1, y_face - 5, y_face + 5, L - sl, L + 1))
        zl = L - p["LatchFromEnd"]
        lid = lid.fuse(Part.makeCylinder(0.8, p["LidThickness"] - 0.6, V(latch_x(p, g, sx), y_face + inward * 0.3, zl), V(0, inward, 0)))
    # Grip grooves in the outer face, to push the lid open; grooves keep the face flat for printing.
    gh = p["GripRidgeHeight"]
    for i in range(3):
        zr = L - 24 + i * 2.5
        lid = lid.cut(box(-half + 3, half - 3, y_face - inward * 1.0, y_face + inward * gh, zr, zr + 1.0))
    if not top:
        # End block: fills the bottom of the USB slot and forms the opening's lower edge.
        rw = p["ReceptacleWidth"] / 2.0 + p["USBPlugClearance"] - p["LidClearance"]
        rh = p["ReceptacleHeight"] / 2.0 + p["USBPlugClearance"]
        ph = p["USBPlugHeight"] / 2.0 + p["USBPlugClearance"]
        y0 = y_face + p["LidThickness"] - 0.01
        lid = lid.fuse(box(-rw, rw, y0, g["y_usb"] - rh, L - e + p["LidClearance"], g["z_usb_tip"]))
        lid = lid.fuse(box(-rw, rw, y0, g["y_usb"] - ph, g["z_usb_tip"] - 0.01, L))
    return lid.removeSplitter()


def build_clamp(p, g):
    """Frame under the Wio board: cross bars at both free ends, side rails outside the pin rows.
    It drops in from below after the stack, its bar ends sit in the side-wall seats, and the
    board lid holds it up."""
    xi = g["w_in"] / 2.0
    y0, y1 = g["y_elec0"] + 0.2, g["y_wio"] - 0.05
    (r0, r1), (f0, f1) = clamp_bars(p, g)
    xs = xi + p["ClampSeat"] - 0.15
    clamp = box(-xs, xs, y0, y1, r0, r1).fuse(box(-xs, xs, y0, y1, f0, f1))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * p["ClampRailInner"], sx * (xi - 0.15)))
        clamp = clamp.fuse(box(x0, x1, y0, y1, r0, f1))
    return clamp.removeSplitter()


def board_stack():
    """Board stack model and USB receptacle from the tube case, in tube coordinates."""
    case = App.openDocument(CASE)
    try:
        stack = case.getObjectsByLabel("BoardStackModel")[0].Shape.copy()
        usb = case.getObjectsByLabel("USBConnector")[0].Shape.copy()
    finally:
        App.closeDocument(case.Name)
    return stack, usb


def main():
    if os.path.exists(TARGET):
        doc = App.openDocument(TARGET)
    else:
        os.makedirs(os.path.dirname(TARGET), exist_ok=True)
        doc = App.newDocument("xiao_wio_18650_box")
    p = sheet_values(doc)
    g = layout(p)
    shapes = {}
    shapes["BoxBody"] = build_body(p, g)
    shapes["BatteryLid"] = build_lid(p, g, True)
    shapes["BoardLid"] = build_lid(p, g, False)

    shapes["BoardClamp"] = build_clamp(p, g)
    # Dummies. In the tube case the Wio underside is at Y = -9.15 and the receptacle tip at Z = 108.4.
    stack, usb = board_stack()
    shift = V(0, g["y_wio"] - (-9.15), g["z_usb_tip"] - 108.4)
    stack.translate(shift)
    usb.translate(shift)
    shapes["BoardStackModel"] = stack
    shapes["USBConnector"] = usb

    yb = g["y_bat_axis"]
    body_len = p["BatteryLength"] - p["BatteryButtonHeight"]
    shapes["Battery"] = Part.makeCylinder(p["BatteryDiameter"] / 2.0, body_len, V(0, yb, g["z_bat0"]), V(0, 0, 1))
    shapes["BatteryButton"] = Part.makeCylinder(p["BatteryButtonDiameter"] / 2.0, p["BatteryButtonHeight"],
                                                V(0, yb, g["z_shoulder"]), V(0, 0, 1))
    cw = p["ContactPlateWidth"] / 2.0
    shapes["NegativeContact"] = box(-cw, cw, yb - p["NegativePlateHeight"] / 2, yb + p["NegativePlateHeight"] / 2,
                                    g["z_neg_face"] - p["NegativePlateThickness"], g["z_neg_face"])
    shapes["SpringEnvelope"] = Part.makeCylinder(p["SpringDiameter"] / 2.0, p["SpringWorkingHeight"],
                                                 V(0, yb, g["z_neg_face"]), V(0, 0, 1))
    shapes["PositiveContact"] = box(-cw, cw, yb - p["PositivePlateHeight"] / 2, yb + p["PositivePlateHeight"] / 2,
                                    g["z_plate0"], g["z_plate0"] + p["PositivePlateThickness"])
    y_sma = (g["y_elec0"] + g["y_div0"]) / 2.0
    e = p["EndWall"]
    shapes["SmaBulkhead"] = Part.makeCylinder(3.175, p["SmaThreadLength"], V(0, y_sma, e + p["SmaNutDepth"]), V(0, 0, -1)).fuse(
        Part.makeCylinder(p["SmaNutDiameter"] / 2.0, p["SmaNutDepth"], V(0, y_sma, e), V(0, 0, 1)))
    pw, ph = p["USBPlugWidth"] / 2.0, p["USBPlugHeight"] / 2.0
    shapes["USBPlug"] = box(-pw, pw, g["y_usb"] - ph, g["y_usb"] + ph, g["z_usb_tip"], g["L"] + 20)

    for label, shape in shapes.items():
        found = doc.getObjectsByLabel(label)
        obj = found[0] if found else doc.addObject("Part::Feature", label)
        obj.Label = label
        obj.Shape = shape
    doc.recompute()
    for label in ("BoxBody", "BatteryLid", "BoardLid", "BoardClamp"):
        part = doc.getObjectsByLabel(label)[0].Shape
        assert part.isValid() and len(part.Solids) == 1, (label, part.isValid(), len(part.Solids))
    if doc.FileName:
        doc.save()
    else:
        doc.saveAs(TARGET)
    App.closeDocument(doc.Name)
    print("BUILD_BOX_CHECK=" + repr({k: round(v, 2) for k, v in g.items()}))


main()
