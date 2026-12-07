"""Build or rebuild the GoPro-mount box (run with freecadcmd).

A small box for the XIAO nRF52840 + Wio-SX1262 stack and a 21350 or 17350 vape cell in line,
as in the tube case: boards at the USB end, the cell behind them, the antenna pigtail running
back over the cell to the SMA in the rear wall. The stack and the cell lie upside down: the
XIAO's USB-C is next to the bottom, and its hole sits wholly in the deep `Lid`, so no tab is
needed. The `Shell` comes down over everything; three M3 screws come up through the lid into
heat-set inserts in the shell's posts. Under the lid goes either nothing (flat bottom), the
`GoProPlate` (a quick-release buckle that slides into a standard GoPro base) or the
`GoProFingers` plate (two fingers for a GoPro buckle's three, with the M5 thumbscrew).

Coordinates: X across, Y up (lid at the bottom), Z along the box from the SMA end (Z = 0) to
the USB end (Z = L).

Creates gopro-box/cad/xiao_wio_gopro_box.FCStd on the first run; later runs read its
`Parameters` sheet. The tube case document is only read, for the board stack model.
"""
import math
import os

import FreeCAD as App
import Part

try:
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    HERE = os.getcwd()
HERE = os.environ.get("GOPRO_DIR", HERE)
REPO = os.path.dirname(HERE)
TARGET = os.environ.get("GOPRO_TARGET", os.path.join(HERE, "cad", "xiao_wio_gopro_box.FCStd"))
CASE = os.path.join(REPO, "cad", "xiao_wio_18650_tube_case.FCStd")
V = App.Vector

DEFAULTS = [
    ("Cell: 21350 as measured on the photo, 17350 through a sleeve (estimates, to be fitted)", None),
    ("BatteryDiameter", 21.5), ("BatteryPocketLength", 37.0), ("BatteryClearance", 0.4), ("Cell17Diameter", 17.6),
    ("Board stack (tube case model)", None),
    ("BoardWidth", 18.0), ("BoardClearance", 0.3), ("StackHeight", 16.65), ("PinLength", 4.35), ("PinFloorGap", 0.5),
    ("USBCenterAboveWio", 15.0), ("ShieldAboveWio", 15.0), ("USBTipInset", 1.0), ("WioRearFromTip", 22.85),
    ("WioFrontFromTip", 1.35), ("IpexBehindWio", 5.7), ("ReceptacleWidth", 9.0), ("ReceptacleHeight", 3.3),
    ("USBPlugWidth", 12.5), ("USBPlugHeight", 6.5), ("USBPlugClearance", 0.4),
    ("Box", None),
    ("Wall", 2.2), ("Ceiling", 2.0), ("LidFloor", 2.0), ("EdgeRadius", 2.5), ("InnerRadius", 1.5), ("ChannelHeight", 2.5),
    ("UsbHoleFloor", 1.5), ("UsbHoleRoof", 1.5), ("InsertSlide", 1.5), ("CornerRadius", 2.5),
    ("LipHeight", 1.5), ("LipThickness", 1.0), ("LipClearance", 0.15), ("ColumnGap", 1.0),
    ("Screws: M3 into heat-set inserts", None),
    ("PostDiameter", 7.0), ("PostGap", 0.5), ("InsertHole", 4.0), ("InsertDepth", 6.0), ("ScrewHole", 3.4),
    ("HeadCounterbore", 6.0), ("HeadDepth", 3.0), ("CountersinkDiameter", 6.0),
    ("SMA bulkhead", None),
    ("SmaHoleDiameter", 6.6), ("SmaNutDiameter", 9.6), ("SmaNutDepth", 3.0), ("SmaThreadLength", 11.0),
    ("SmaRecessDiameter", 10.2), ("SmaRecessDepth", 5.0), ("SmaRecessFloor", 2.0), ("SmaBossDiameter", 14.0),
    ("PinCeilingGap", 0.5), ("PigtailRoom", 5.0), ("TapeDepth", 0.3), ("FingerFillet", 0.8), ("FingerRootFillet", 1.2),
    ("GoPro quick-release base (from j-h-a/go-pro-mounts, WTFPL; to be fitted)", None),
    ("QrInteriorWidth", 28.6), ("QrInteriorHeight", 4.9), ("QrRoofOverhang", 3.0), ("QrRoofTop", 7.3),
    ("QrWallMax", 3.95), ("QrLength", 25.6), ("QrGuideWidth", 3.5), ("QrGuideHeight", 2.0), ("QrClearance", 0.3),
    ("PlateThickness", 3.0), ("ArmThickness", 2.0), ("ArmGap", 0.6), ("ToothDepth", 0.95), ("ToothLength", 2.0),
    ("GripLength", 6.0),
    ("GoPro fingers (standard, after ridercz/GoProScad, MIT)", None),
    ("FingerWidth", 3.0), ("FingerSlit", 3.5), ("FingerDiameter", 15.0), ("FingerHole", 5.5), ("FingerHeight", 17.0),
    ("GoPro dummies for pictures: base (socket) and three-prong buckle, never printed", None),
    ("QrBaseWidth", 37.5), ("QrBaseLength", 49.5), ("QrBaseThickness", 3.0), ("QrBaseCorner", 7.0), ("QrGuideLength", 34.0),
    ("BuckleDeck", 2.5), ("BuckleWidth", 41.0), ("BuckleLength", 32.0),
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
    return {n: float(getattr(sheet.get(n), "Value", sheet.get(n))) for n, v in DEFAULTS if v is not None}


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def ycyl(r, y0, y1, x, z):
    y0, y1 = sorted((y0, y1))
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def zcyl(r, z0, z1, x, y):
    z0, z1 = sorted((z0, z1))
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def rounded_block(x0, x1, y0, y1, z0, z1, r):
    """Block with its four Y-parallel edges rounded."""
    solid = box(x0, x1, y0, y1, z0, z1)
    edges = [e for e in solid.Edges if abs(e.BoundBox.YLength - (y1 - y0)) < 1e-6 and e.BoundBox.XLength < 1e-6]
    return solid.makeFillet(r, edges) if r > 0 else solid


def soft_block(x0, x1, y0, y1, z0, z1, r):
    """Block with all twelve edges rounded."""
    solid = box(x0, x1, y0, y1, z0, z1)
    return solid.makeFillet(r, solid.Edges)


def layout(p):
    """Heights follow from the USB hole: it sits wholly in the lid's front wall, UsbHoleFloor above
    the bottom, and the lid's rim rises UsbHoleRoof above it. The stack hangs from there, upside
    down, and the cell sits on the floor with the pigtail channel above it."""
    g = {}
    g["bat_w"] = p["BatteryDiameter"] + 2 * p["BatteryClearance"]
    g["stk_w"] = p["BoardWidth"] + 2 * p["BoardClearance"]
    g["w_in"] = max(g["bat_w"], g["stk_w"])
    g["W"] = g["w_in"] + 2 * p["Wall"]
    g["x_bat"] = g["x_stk"] = 0.0
    xi = g["w_in"] / 2.0
    pd = p["PostDiameter"]
    r = pd / 2.0
    ph = p["USBPlugHeight"] / 2.0 + p["USBPlugClearance"]
    g["y_floor"] = p["LidFloor"]
    g["y_bat"] = g["y_floor"] + p["BatteryClearance"] + p["BatteryDiameter"] / 2.0
    # The cell and its pigtail channel set the ceiling; the stack is pushed up to it (pins
    # PinCeilingGap under it), so the pigtail climbs as little as possible to its channel.
    y_ceil_cell = g["y_bat"] + p["BatteryDiameter"] / 2.0 + p["BatteryClearance"] + p["ChannelHeight"]
    y_usb_low = p["UsbHoleFloor"] + ph
    g["y_ceil"] = max(y_ceil_cell, y_usb_low + p["USBCenterAboveWio"] + p["PinLength"] + p["PinCeilingGap"])
    g["y_pins"] = g["y_ceil"] - p["PinCeilingGap"]
    g["y_wio"] = g["y_pins"] - p["PinLength"]                 # the Wio's underside, now facing up
    g["y_usb"] = g["y_wio"] - p["USBCenterAboveWio"]
    g["y_split"] = g["y_usb"] + ph + p["UsbHoleRoof"]
    g["H"] = g["y_ceil"] + p["Ceiling"]
    g["z_in0"] = p["Wall"]
    # The SMA is sunk in an outside recess; the wall is thickened round it, and the bulkhead's
    # inner nut sits on that boss.
    g["z_sma_boss"] = p["SmaRecessDepth"] + p["SmaRecessFloor"]
    # Behind the inner nut, PigtailRoom lets the pigtail bend up to its channel over the cell.
    g["z_bat0"] = max(g["z_in0"] + pd + p["PostGap"], g["z_sma_boss"] + p["SmaNutDepth"] + p["PigtailRoom"])
    g["z_bat1"] = g["z_bat0"] + p["BatteryPocketLength"]
    # Room behind the stack to slide it InsertSlide back while it goes in.
    g["z_wio0"] = g["z_bat1"] + p["PostGap"] + pd + p["InsertSlide"] + 0.3
    g["z_tip"] = g["z_wio0"] + p["WioRearFromTip"]
    g["L"] = g["z_tip"] + p["USBTipInset"]
    g["z_in1"] = g["L"] - p["Wall"]
    g["z_wio1"] = g["z_tip"] - p["WioFrontFromTip"]
    # Posts sink 0.8 mm into the walls; the front one stands on the left, as the flipped Wio's
    # U.FL plug is on the right there.
    s = r - 0.8
    g["posts"] = [(-xi + s, g["z_in0"] + s), (xi - s, g["z_in0"] + s), (-xi + s, g["z_bat1"] + p["PostGap"] + r)]
    g["x_sma"] = 0.0
    # As high as the recess allows, close to the pigtail channel over the cell.
    g["y_sma"] = g["y_ceil"] - p["SmaRecessDiameter"] / 2.0 - 1.0
    return g


def body_and_cavity(p, g):
    W, L, H, xi = g["W"], g["L"], g["H"], g["w_in"] / 2.0
    body = soft_block(-W / 2, W / 2, 0, H, 0, L, p["EdgeRadius"])
    cavity = soft_block(-xi, xi, g["y_floor"], g["y_ceil"], g["z_in0"], g["z_in1"], p["InnerRadius"])
    return body, cavity


def rabbet_band(p, g, grow=0.0):
    xi, z0, z1 = g["w_in"] / 2.0, g["z_in0"], g["z_in1"]
    t = p["LipThickness"] - grow
    y0 = g["y_split"] - 1 if grow == 0 else g["y_split"] - 0.01
    y1 = g["y_split"] + p["LipHeight"] - (grow if grow else 0)
    band = box(-xi - t, xi + t, y0, y1, z0 - t, z1 + t)
    return band.cut(box(-xi, xi, y0 - 1, y1 + 1, z0, z1))


def build_shell(p, g):
    body, cavity = body_and_cavity(p, g)
    shell = body.common(box(-50, 50, g["y_split"], g["H"] + 1, -1, g["L"] + 1)).cut(cavity)
    r = p["PostDiameter"] / 2.0
    for x, z in g["posts"]:
        shell = shell.fuse(ycyl(r, g["y_split"], g["y_ceil"] + 0.5, x, z).common(body))
    for x, z in g["posts"]:
        shell = shell.cut(ycyl(p["InsertHole"] / 2.0, g["y_split"] - 1, g["y_split"] + p["InsertDepth"], x, z))
        shell = shell.cut(ycyl(1.4, g["y_split"], g["y_split"] + p["InsertDepth"] + 2.0, x, z))
    # Rabbet for the lid's tongue, inside the wall thickness.
    shell = shell.cut(rabbet_band(p, g))
    xs, yc = g["x_stk"], g["y_ceil"] + 0.01
    # Ribs down onto the Wio's pin-free ends hold the stack against the lid's support.
    for za, zb in ((g["z_wio0"] + 0.2, g["z_wio0"] + 2.6), (g["z_wio1"] - 2.6, g["z_wio1"] - 0.2)):
        shell = shell.fuse(box(xs - 8.7, xs + 8.7, g["y_wio"] + 0.05, yc, za, zb))
    # Stop behind the Wio board, left of its U.FL plug: the stack cannot slide back off its USB hole.
    shell = shell.fuse(box(xs - 8.7, xs + 1.5, g["y_wio"] - 2.0, yc, g["z_wio0"] - 0.3 - 1.5, g["z_wio0"] - 0.3))
    # Saddles over the cell, split in the middle for the pigtail channel.
    rb = p["BatteryDiameter"] / 2.0
    for zc in (g["z_bat0"] + 8, g["z_bat1"] - 8):
        for sx in (-1, 1):
            x0, x1 = sorted((g["x_bat"] + sx * 3.0, g["x_bat"] + sx * 9.0))
            rib = box(x0, x1, g["y_bat"], yc, zc - 1.0, zc + 1.0)
            shell = shell.fuse(rib.cut(zcyl(rb + p["BatteryClearance"], zc - 2, zc + 2, g["x_bat"], g["y_bat"])))
    # SMA bulkhead, centred between the rear posts and sunk as in the tube case: a boss thickens
    # the rear wall, an outside recess takes the antenna's base and the outer nut.
    xa, ya = g["x_sma"], g["y_sma"]
    shell = shell.fuse(zcyl(p["SmaBossDiameter"] / 2.0, g["z_in0"] - 0.5, g["z_sma_boss"], xa, ya))
    shell = shell.cut(zcyl(p["SmaRecessDiameter"] / 2.0, -1, p["SmaRecessDepth"], xa, ya))
    shell = shell.cut(zcyl(p["SmaHoleDiameter"] / 2.0, -1, g["z_sma_boss"] + 1, xa, ya))
    shell = shell.cut(rabbet_band(p, g))  # the boss reaches the joint: keep the rabbet clear
    return shell.removeSplitter()


def build_lid(p, g):
    body, cavity = body_and_cavity(p, g)
    lid = body.common(box(-50, 50, -1, g["y_split"], -1, g["L"] + 1)).cut(cavity)
    c = p["LipClearance"]
    lid = lid.fuse(rabbet_band(p, g, c))
    # Bosses under the posts, up to the joint; counterbored screw holes from below.
    r = p["PostDiameter"] / 2.0
    for x, z in g["posts"]:
        lid = lid.fuse(ycyl(r, g["y_floor"] - 0.5, g["y_split"] - 0.05, x, z).common(body))
    for x, z in g["posts"]:
        lid = lid.cut(ycyl(p["ScrewHole"] / 2.0, -1, g["y_split"], x, z))
        lid = lid.cut(ycyl(p["HeadCounterbore"] / 2.0, -1, p["HeadDepth"], x, z))
    # USB-C hole, wholly in the front wall: receptacle-sized inside, plug-sized in the outer mm.
    xs, yu, L = g["x_stk"], g["y_usb"], g["L"]
    rw = p["ReceptacleWidth"] / 2.0 + p["USBPlugClearance"]
    rh = p["ReceptacleHeight"] / 2.0 + p["USBPlugClearance"]
    pw = p["USBPlugWidth"] / 2.0 + p["USBPlugClearance"]
    ph = p["USBPlugHeight"] / 2.0 + p["USBPlugClearance"]
    lid = lid.cut(box(xs - rw, xs + rw, yu - rh, yu + rh, g["z_in1"] - 1.0, L + 1))
    lid = lid.cut(box(xs - pw, xs + pw, yu - ph, yu + ph, g["z_tip"], L + 1))
    # Support under the XIAO's rear end (its front end rides in the USB hole); the stack slides
    # over it while it goes in.
    y_xiao = g["y_wio"] - p["ShieldAboveWio"]
    z_x0 = g["z_wio0"] + 0.5
    lid = lid.fuse(box(xs - 8.0, xs + 8.0, g["y_floor"] - 0.5, y_xiao - 0.05, z_x0 + 0.2, z_x0 + 2.6))
    # Saddles under the cell.
    rb = p["BatteryDiameter"] / 2.0
    for zc in (g["z_bat0"] + 8, g["z_bat1"] - 8):
        rib = box(g["x_bat"] - 9, g["x_bat"] + 9, g["y_floor"] - 0.5, g["y_bat"], zc - 1.0, zc + 1.0)
        lid = lid.fuse(rib.cut(zcyl(rb + p["BatteryClearance"], zc - 2, zc + 2, g["x_bat"], g["y_bat"])))
    return lid.removeSplitter()


def lead_chamfer(y_top, depth, z_start, half_x=40.0):
    """45-degree wedge removing the -Z end of a feature that hangs below y_top, so a plate
    printed standing on its Z = 0 end has no flat overhang there."""
    pts = [V(-half_x, y_top + 0.01, z_start - 0.01), V(-half_x, y_top - depth - 0.01, z_start - 0.01),
           V(-half_x, y_top - depth - 0.01, z_start + depth + 0.01), V(-half_x, y_top + 0.01, z_start - 0.01)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(2 * half_x, 0, 0))


def plate_base(p, g, half_w=None):
    """Plate under the lid with countersunk holes for the three screws."""
    W, L, t = g["W"], g["L"], p["PlateThickness"]
    hw = max(W / 2.0, half_w or 0.0)
    plate = soft_block(-hw, hw, -t, 0, 0, L, min(p["EdgeRadius"], t / 2.0 - 0.05))
    for x, z in g["posts"]:
        plate = plate.cut(ycyl(p["ScrewHole"] / 2.0, -t - 1, 1, x, z))
        cs = p["CountersinkDiameter"] / 2.0
        plate = plate.cut(Part.makeCone(cs, p["ScrewHole"] / 2.0, cs - p["ScrewHole"] / 2.0, V(x, -t - 0.01, z), V(0, 1, 0)))
    return plate


def build_gopro_plate(p, g):
    """Quick-release buckle: a T tongue under the base's roof, and two sprung side arms whose
    teeth hook the far end of the base's side walls."""
    c = p["QrClearance"]
    half_in = p["QrInteriorWidth"] / 2.0
    wall_out = half_in + p["QrWallMax"]
    # The buckle is wider than the box: the plate widens to carry its arms.
    plate = plate_base(p, g, wall_out + c + p["ArmThickness"] + 1.0)
    yb = -p["PlateThickness"]
    roof = p["QrRoofTop"] - p["QrInteriorHeight"]
    # The tongue ends short of the front screw, whose countersink it would otherwise cover.
    zb = g["posts"][2][1] - p["CountersinkDiameter"] / 2.0 - 0.5
    za = zb - p["QrLength"]
    neck_x = half_in - p["QrRoofOverhang"] - c
    y_neck = yb - roof - c
    y_bot = yb - p["QrRoofTop"]
    tongue = box(-neck_x, neck_x, yb + 0.01, y_neck, za, zb)
    tongue = tongue.fuse(box(-(half_in - c), half_in - c, y_neck, y_bot + c, za, zb))
    tongue = tongue.cut(box(-(p["QrGuideWidth"] / 2 + c), p["QrGuideWidth"] / 2 + c, y_bot - 1, y_bot + c + p["QrGuideHeight"] + c, za - 1, zb + 1))
    plate = plate.fuse(tongue.cut(lead_chamfer(yb, yb - y_bot, za)))
    xa0, xa1 = wall_out + c, wall_out + c + p["ArmThickness"]
    for sx in (-1, 1):
        x0, x1 = sorted((sx * xa0, sx * xa1))
        # Stop block ahead of the base's walls, which also roots the arm; both are chamfered
        # at their -Z end for printing.
        s0, s1 = sorted((sx * (half_in + c), sx * xa1))
        z_end = zb + p["ToothLength"] + p["GripLength"]
        root = box(s0, s1, yb + 0.01, y_bot + c, za - 4.0, za - c)
        # Arm, free above (ArmGap) and along its length, rooted at the stop block.
        arm = box(x0, x1, yb - p["ArmGap"], y_bot + c, za - 4.0, z_end)
        plate = plate.fuse(root.fuse(arm).cut(lead_chamfer(yb, yb - y_bot, za - 4.0)))
        # Tooth just past the walls' far end, ramped on its leading side.
        xt = sx * (xa0 - p["ToothDepth"])
        tooth = Part.Face(Part.makePolygon([V(sx * xa0, 0, zb + c), V(xt, 0, zb + c), V(xt, 0, zb + c + 0.6),
                                            V(sx * xa0, 0, zb + c + p["ToothLength"]), V(sx * xa0, 0, zb + c)]))
        tooth.translate(V(0, y_bot + c, 0))
        plate = plate.fuse(tooth.extrude(V(0, p["QrRoofTop"] - c - p["ArmGap"], 0)))
        # Grip ribs on the outside of the arm end, to squeeze it open.
        for k in range(3):
            zr = zb + p["ToothLength"] + 1.0 + k * 1.6
            g0, g1 = sorted((sx * xa1, sx * (xa1 + 0.6)))
            plate = plate.fuse(box(g0, g1, yb - p["ArmGap"] - 0.5, y_bot + c + 0.5, zr, zr + 0.8))
    return plate.removeSplitter()


def build_fingers_plate(p, g):
    """Two GoPro fingers (3 mm, 3.5 mm slit, R7.5 ends, M5 hole) under a plate: they interleave
    with a buckle's three fingers and take its thumbscrew. The screw runs across the box, so the
    box pitches about it. Prints plate down, fingers up."""
    plate = plate_base(p, g)
    t = p["PlateThickness"]
    fw, slit = p["FingerWidth"], p["FingerSlit"]
    rr = p["FingerDiameter"] / 2.0
    # A third of the way from the SMA end, on the side with two screws.
    zc = g["L"] / 3.0
    y_hole = -t - (p["FingerHeight"] - rr)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * slit / 2.0, sx * (slit / 2.0 + fw)))
        leg = box(x0, x1, y_hole, -t + 0.01, zc - rr, zc + rr)
        leg = leg.fuse(Part.makeCylinder(rr, x1 - x0, V(x0, y_hole, zc), V(1, 0, 0))).removeSplitter()
        leg = leg.cut(Part.makeCylinder(p["FingerHole"] / 2.0, x1 - x0 + 2, V(x0 - 1, y_hole, zc), V(1, 0, 0)))
        # Round the finger's free edges (not the face that joins the plate).
        free = [e for e in leg.Edges if e.BoundBox.YMax < -t - 0.05]
        try:
            leg = leg.makeFillet(p["FingerFillet"], free)
        except Exception:
            pass
        plate = plate.fuse(leg)
    plate = plate.removeSplitter()
    # Root fillets where the fingers meet the plate.
    root = [e for e in plate.Edges if abs(e.BoundBox.YMax + t) < 1e-4 and abs(e.BoundBox.YMin + t) < 1e-4
            and e.BoundBox.ZMin > zc - rr - 0.5 and e.BoundBox.ZMax < zc + rr + 0.5
            and abs(e.BoundBox.Center.x) < slit / 2.0 + fw + 0.5]
    try:
        plate = plate.makeFillet(p["FingerRootFillet"], root)
    except Exception:
        pass
    # Pocket for double-sided tape on the face against the lid, clear of the screws.
    xf = g["posts"][2][0]
    r = p["PostDiameter"] / 2.0
    side = 1.0 if xf < 0 else -1.0
    x_in = xf + side * (r + 1.0)
    x_out = side * (g["W"] / 2.0 - 3.0)
    z0 = max(z for x, z in g["posts"][:2]) + r + 1.0
    plate = plate.cut(box(x_in, x_out, -p["TapeDepth"], 1, z0, g["L"] - 3.0))
    return plate.removeSplitter()


def build_sleeve(p, g):
    ro = p["BatteryDiameter"] / 2.0
    ri = p["Cell17Diameter"] / 2.0
    length = p["BatteryPocketLength"] - 2.0
    return zcyl(ro, g["z_bat0"] + 1.0, g["z_bat0"] + 1.0 + length, g["x_bat"], g["y_bat"]).cut(
        zcyl(ri, g["z_bat0"], g["z_bat1"], g["x_bat"], g["y_bat"]))


def qr_socket(p, y_top, z0):
    """GoPro quick-release base (the socket a buckle slides into), after j-h-a/go-pro-mounts:
    a plate, two walls with inward roofs, a centre guide. y_top is the top of its walls, z0 the
    end its walls start at. A dummy for pictures and clearance checks."""
    half_in, L = p["QrInteriorWidth"] / 2.0, p["QrLength"]
    y0 = y_top - p["QrRoofTop"]
    zc = z0 + L / 2.0
    bw, bl = p["QrBaseWidth"] / 2.0, p["QrBaseLength"] / 2.0
    out = rounded_block(-bw, bw, y0 - p["QrBaseThickness"], y0, zc - bl, zc + bl, p["QrBaseCorner"])
    for sx in (-1, 1):
        x0, x1 = sorted((sx * half_in, sx * (half_in + p["QrWallMax"])))
        out = out.fuse(box(x0, x1, y0 - 0.01, y_top, z0, z0 + L))
        r0, r1 = sorted((sx * (half_in - p["QrRoofOverhang"]), sx * half_in))
        out = out.fuse(box(r0, r1, y0 + p["QrInteriorHeight"], y_top, z0, z0 + L))
    gw, gl = p["QrGuideWidth"] / 2.0, p["QrGuideLength"] / 2.0
    out = out.fuse(box(-gw, gw, y0 - 0.01, y0 + p["QrGuideHeight"], zc - gl, zc + gl))
    return out.removeSplitter()


def gopro_buckle(p, g):
    """Three-prong GoPro buckle under the fingers plate, its thumbscrew, and the base it slides
    into. Dummies for pictures and clearance checks only."""
    t, rr = p["PlateThickness"], p["FingerDiameter"] / 2.0
    zc = g["L"] / 3.0
    y_hole = -t - (p["FingerHeight"] - rr)
    y_deck = y_hole - (p["FingerHeight"] - rr)          # the prongs' root, standard reach
    y_dbot = y_deck - p["BuckleDeck"]
    bw, bl = p["BuckleWidth"] / 2.0, p["BuckleLength"] / 2.0
    c = p["QrClearance"]
    buckle = rounded_block(-bw, bw, y_dbot, y_deck, zc - bl, zc + bl, 3.0)
    # Prongs between and outside the box's two fingers, a quarter mm clear of them.
    inner = p["FingerSlit"] / 2.0
    outer = inner + p["FingerWidth"]
    pw = p["FingerWidth"]
    for x0 in (-pw / 2.0, outer + 0.25, -(outer + 0.25 + pw)):
        leg = box(x0, x0 + pw, y_deck - 0.01, y_hole, zc - rr, zc + rr)
        leg = leg.fuse(Part.makeCylinder(rr, pw, V(x0, y_hole, zc), V(1, 0, 0)))
        buckle = buckle.fuse(leg.cut(Part.makeCylinder(p["FingerHole"] / 2.0, pw + 2, V(x0 - 1, y_hole, zc), V(1, 0, 0))))
    # Tongue under the deck, as on GoProPlate.
    half_in = p["QrInteriorWidth"] / 2.0
    za, zb = zc - p["QrLength"] / 2.0, zc + p["QrLength"] / 2.0
    roof = p["QrRoofTop"] - p["QrInteriorHeight"]
    neck = half_in - p["QrRoofOverhang"] - c
    y_neck, y_bot = y_dbot - roof - c, y_dbot - p["QrRoofTop"]
    tongue = box(-neck, neck, y_dbot + 0.01, y_neck, za, zb).fuse(box(-(half_in - c), half_in - c, y_neck, y_bot + c, za, zb))
    tongue = tongue.cut(box(-(p["QrGuideWidth"] / 2 + c), p["QrGuideWidth"] / 2 + c, y_bot - 1, y_bot + c + p["QrGuideHeight"] + c, za - 1, zb + 1))
    buckle = buckle.fuse(tongue)
    # Sprung arms outside the base's walls.
    xa0 = half_in + p["QrWallMax"] + c
    for sx in (-1, 1):
        x0, x1 = sorted((sx * xa0, sx * bw))
        buckle = buckle.fuse(box(x0, x1, y_dbot + 0.01, y_bot + c, zc - bl, zc + bl))
    # Thumbscrew: shank through all five prongs, knob on +X, nut on -X.
    xo = outer + 0.25 + pw
    screw = Part.makeCylinder(2.4, 2 * xo + 0.6, V(-xo - 0.3, y_hole, zc), V(1, 0, 0))
    knob = Part.makeCylinder(7.0, 9.0, V(xo + 0.3, y_hole, zc), V(1, 0, 0))
    for k in range(6):
        a = math.radians(60 * k)
        knob = knob.fuse(Part.makeCylinder(2.0, 9.0, V(xo + 0.3, y_hole + 7.0 * math.sin(a), zc + 7.0 * math.cos(a)), V(1, 0, 0)))
    nut = Part.makePolygon([V(-xo - 0.3, y_hole + 4.6 * math.sin(math.radians(60 * k + 30)), zc + 4.6 * math.cos(math.radians(60 * k + 30))) for k in range(7)])
    nut = Part.Face(nut).extrude(V(-4.0, 0, 0))
    thumbscrew = screw.fuse(knob).fuse(nut).removeSplitter()
    return buckle.removeSplitter(), thumbscrew, qr_socket(p, y_dbot, za)


def board_stack(g):
    case = App.openDocument(CASE)
    try:
        stack = case.getObjectsByLabel("BoardStackModel")[0].Shape.copy()
        usb = case.getObjectsByLabel("USBConnector")[0].Shape.copy()
    finally:
        App.closeDocument(case.Name)
    # Tube case: Wio underside at Y = -9.15, receptacle tip at Z = 108.4, centred on X = 0.
    # Turned upside down about the long axis, then moved into place.
    for s in (stack, usb):
        s.rotate(V(0, 0, 0), V(0, 0, 1), 180)
        s.translate(V(g["x_stk"], g["y_wio"] - 9.15, g["z_tip"] - 108.4))
    return stack, usb


def main():
    if os.path.exists(TARGET):
        doc = App.openDocument(TARGET)
    else:
        os.makedirs(os.path.dirname(TARGET), exist_ok=True)
        doc = App.newDocument("xiao_wio_gopro_box")
    p = sheet_values(doc)
    g = layout(p)
    shapes = {
        "Shell": build_shell(p, g),
        "Lid": build_lid(p, g),
        "GoProPlate": build_gopro_plate(p, g),
        "GoProFingers": build_fingers_plate(p, g),
        "Sleeve17350": build_sleeve(p, g),
    }
    stack, usb = board_stack(g)
    shapes["BoardStackModel"] = stack
    shapes["USBConnector"] = usb
    shapes["Battery"] = zcyl(p["BatteryDiameter"] / 2.0, g["z_bat0"] + 0.5, g["z_bat0"] + 35.5, g["x_bat"], g["y_bat"])
    zb = g["z_sma_boss"]
    nut = zcyl(p["SmaNutDiameter"] / 2.0, zb, zb + p["SmaNutDepth"], g["x_sma"], g["y_sma"])
    shapes["SmaBulkhead"] = nut.fuse(zcyl(3.175, zb + p["SmaNutDepth"] - p["SmaThreadLength"], zb + p["SmaNutDepth"], g["x_sma"], g["y_sma"]))
    pw, ph = p["USBPlugWidth"] / 2.0, p["USBPlugHeight"] / 2.0
    shapes["USBPlug"] = box(g["x_stk"] - pw, g["x_stk"] + pw, g["y_usb"] - ph, g["y_usb"] + ph, g["z_tip"], g["L"] + 20)
    # GoPro hardware, dummies for pictures: the base the integrated buckle slides into, and a
    # three-prong buckle with its thumbscrew and base under the fingers plate.
    plate_tongue_z0 = g["posts"][2][1] - p["CountersinkDiameter"] / 2.0 - 0.5 - p["QrLength"]
    shapes["GoProBase"] = qr_socket(p, -p["PlateThickness"], plate_tongue_z0)
    shapes["GoProBuckle"], shapes["GoProThumbscrew"], shapes["GoProBaseFingers"] = gopro_buckle(p, g)
    for old in doc.getObjectsByLabel("BeltPlate"):
        doc.removeObject(old.Name)
    for label, shape in shapes.items():
        found = doc.getObjectsByLabel(label)
        obj = found[0] if found else doc.addObject("Part::Feature", label)
        obj.Label = label
        obj.Shape = shape
    doc.recompute()
    for label in ("Shell", "Lid", "GoProPlate", "GoProFingers", "Sleeve17350"):
        part = doc.getObjectsByLabel(label)[0].Shape
        assert part.isValid() and len(part.Solids) == 1, (label, part.isValid(), len(part.Solids))
    if doc.FileName:
        doc.save()
    else:
        doc.saveAs(TARGET)
    App.closeDocument(doc.Name)
    g.pop("posts")
    print("BUILD_GOPRO_CHECK=" + repr({k: round(v, 2) for k, v in g.items()}))


main()
