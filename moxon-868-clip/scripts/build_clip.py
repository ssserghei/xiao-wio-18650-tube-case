"""Build or rebuild the Moxon 868 MHz clip-on antenna (run with freecadcmd).

Two printed parts, glued with epoxy:
- ClipMount: a half plate on the case's rear face around the SMA, with a C skirt that grips
  the rear end of the case, and a channel for the frame's tongue. The lanyard lug stays free.
- MoxonFrame: thin strips along the Moxon outline with wire grooves, corner gussets, and a
  thicker boom that carries the coax with its sleeve balun over to the plug.

The SMA plug passes through the plate's hole; with the coax fixed in the frame's groove and
the plug screwed on, the clip can neither slide sideways nor lift off.

Creates moxon-868-clip/cad/moxon_868_clip.FCStd on the first run. Later runs read the
`Parameters` sheet in that document and rebuild every shape, so edit the sheet and rerun.
The case document is only read, for the rear-end reference shape.

Coordinates are the case's: Z runs from the antenna end to the USB end, the rear face of
the flange is at Z = -4, +Y is the top of the case (the lug side). The antenna rises
towards -Z and stands beside the case on the -Y (SMA) side.
"""
import math
import os

import FreeCAD as App
import Part

try:
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    HERE = os.getcwd()
HERE = os.environ.get("MOXON_DIR", HERE)
REPO = os.path.dirname(HERE)
TARGET = os.environ.get("MOXON_TARGET", os.path.join(HERE, "cad", "moxon_868_clip.FCStd"))
CASE = os.path.join(REPO, "cad", "xiao_wio_18650_tube_case.FCStd")

V = App.Vector

# Inputs, in mm. Case interface values are read off the case model.
DEFAULTS = [
    # Cebik's 1.5 mm wire values (A 123.5, B 15.3, C 6.8, D 24.0) resonated at 821 MHz in the PETG
    # frame (round 1, 2026-12-04), so they are scaled by 0.952 to land near 862 MHz, below
    # 869.6, leaving the tails to be filed up to frequency.
    ("Moxon, 868 MHz: Cebik x 0.952 for PETG (round 1 resonated at 821 MHz), wire centres", None),
    ("MoxonA", 117.6), ("MoxonB", 14.6), ("MoxonC", 6.5), ("MoxonD", 22.8),
    ("WireDiameter", 1.5), ("WireBendRadius", 2.5), ("FeedGap", 1.0), ("TailGrooveExtra", 3.0),
    ("Coax and sleeve balun (RG316)", None),
    ("CableDiameter", 2.5), ("BalunDiameter", 4.0), ("BalunLength", 59.6), ("FeedLead", 8.0),
    ("CableChannel", 4.4), ("CableBendRadius", 12.0), ("RampLength", 15.0), ("FeedBossWidth", 12.0),
    ("Case interface", None),
    ("BackFaceZ", -4.0), ("CaseRadius", 17.7), ("LugNeckY", 0.0), ("SmaY", -10.0),
    ("PlugDiameter", 9.5), ("PlugLength", 28.0),
    ("Mount", None),
    ("PlateThickness", 3.0), ("PlateGap", 0.05), ("PlateNeckClearance", 0.5), ("PlugHoleDiameter", 11.0),
    ("SkirtThickness", 2.0), ("SkirtBottomZ", 9.0), ("SkirtInterference", 0.1), ("SkirtOpeningAngle", 140.0),
    ("SkirtLeadIn", 1.0), ("SocketWall", 2.25), ("SocketClearance", 0.15), ("SocketBack", 3.0),
    ("Frame", None),
    ("StripWidth", 4.0), ("StripThickness", 3.6), ("CornerGusset", 8.0), ("FrameLift", 25.0),
    ("BoomWidth", 7.0), ("BoomThickness", 7.8), ("GussetLeg", 10.0), ("PlugTopGap", 1.0),
    ("TongueWidth", 6.0), ("TongueThickness", 6.0), ("FeedPocketDepth", 2.2),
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
    # Parameters added after the document was made go to the end of the sheet.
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


def zcyl(r, z0, z1, x=0.0, y=0.0):
    z0, z1 = sorted((z0, z1))
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def rounded_path(points, radius, x):
    """Open polyline in the plane X = x, with right-angle corners rounded to radius."""
    pts = [V(x, y, z) for y, z in points]
    edges = []
    start = pts[0]
    for i in range(1, len(pts) - 1):
        a, p, b = pts[i - 1], pts[i], pts[i + 1]
        u = (p - a).normalize()
        w = (b - p).normalize()
        t0 = p - u * radius
        t1 = p + w * radius
        centre = t0 + w * radius
        mid = centre + ((p - centre).normalize() * radius)
        if (t0 - start).Length > 1e-6:
            edges.append(Part.LineSegment(start, t0).toShape())
        edges.append(Part.Arc(t0, mid, t1).toShape())
        start = t1
    edges.append(Part.LineSegment(start, pts[-1]).toShape())
    return Part.Wire(edges)


def trim_path(path, length):
    """The first `length` mm of an open path."""
    edges, left = [], length
    for edge in path.OrderedEdges:
        if edge.Length <= left:
            edges.append(edge)
            left -= edge.Length
            continue
        if left > 1e-6:
            u = edge.getParameterByLength(left)
            edges.append(Part.Edge(edge.Curve, edge.FirstParameter, u) if edge.FirstParameter < u else edge)
        break
    return Part.Wire(edges)


def groove(path, width, x0, x1):
    """Slot of the given width around an open path in a plane X = const, from x0 to x1."""
    face = Part.Face(path.makeOffset2D(width / 2.0, 0, False, False, False))
    face.translate(V(x0 - path.Vertexes[0].Point.x, 0, 0))
    return face.extrude(V(x1 - x0, 0, 0))


def tube(path, diameter):
    first = path.OrderedEdges[0]
    start = first.valueAt(first.FirstParameter)
    tangent = first.tangentAt(first.FirstParameter)
    circle = Part.Wire(Part.makeCircle(diameter / 2.0, start, tangent))
    return path.makePipeShell([circle], True, True)


def tube_edges(wire, diameter):
    """Tube along a wire edge by edge, with balls at the joints; copes with small kinks."""
    solid = None
    for edge in wire.OrderedEdges:
        start = edge.valueAt(edge.FirstParameter)
        circle = Part.Wire(Part.makeCircle(diameter / 2.0, start, edge.tangentAt(edge.FirstParameter)))
        piece = Part.Wire([edge]).makePipeShell([circle], True, True)
        piece = piece.fuse(Part.makeSphere(diameter / 2.0, start))
        solid = piece if solid is None else solid.fuse(piece)
    return solid.removeSplitter()


def roofed_groove(path, width, x_bed):
    """Wire groove opening onto the bed face (X = x_bed), with a 45-degree roof so it prints
    without bridges. Swept along a path in a plane X = const; flat ends at the path ends."""
    first = path.OrderedEdges[0]
    start = first.valueAt(first.FirstParameter)
    t = first.tangentAt(first.FirstParameter)
    n = V(1, 0, 0).cross(t).normalize()
    h = width / 2.0
    pts = [(x_bed - 1.0, -h), (x_bed + width, -h), (x_bed + width + h, 0.0), (x_bed + width, h), (x_bed - 1.0, h)]
    profile = Part.makePolygon([V(x, start.y, start.z) + n * v for x, v in pts] + [V(pts[0][0], start.y, start.z) + n * pts[0][1]])
    sweep = Part.BRepOffsetAPI.MakePipeShell(path)
    sweep.setBiNormalMode(V(1, 0, 0))
    sweep.add(profile)
    sweep.build()
    sweep.makeSolid()
    return sweep.shape()


def roofed_pocket(x_bed, depth, y0, y1, z_mid, half):
    """Pocket opening onto the bed face, running along Y, with a 45-degree roof across Z."""
    pts = [V(x_bed - 1.0, y0, z_mid - half), V(x_bed + depth, y0, z_mid - half), V(x_bed + depth + half, y0, z_mid),
           V(x_bed + depth, y0, z_mid + half), V(x_bed - 1.0, y0, z_mid + half), V(x_bed - 1.0, y0, z_mid - half)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, y1 - y0, 0))


def triangle(x0, x1, corner, a, b):
    """Right triangle in the YZ plane with its right angle at corner, legs to a and b, from x0 to x1."""
    pts = [V(x0, corner[0], corner[1]), V(x0, a[0], a[1]), V(x0, b[0], b[1]), V(x0, corner[0], corner[1])]
    return Part.Face(Part.makePolygon(pts)).extrude(V(x1 - x0, 0, 0))


def layout(p):
    """Positions shared by both parts."""
    r_in = p["CaseRadius"] - p["SkirtInterference"]
    r_out = r_in + p["SkirtThickness"]
    y_ref = -(r_out + p["SocketBack"] + p["SocketClearance"] + p["TongueWidth"] / 2.0)
    moxon_e = p["MoxonB"] + p["MoxonC"] + p["MoxonD"]
    plug_top = p["BackFaceZ"] - p["PlugLength"]
    post_end = plug_top - p["PlugTopGap"]
    z_mid = post_end - p["CableBendRadius"] - 1.0 - p["FrameLift"]
    # The coax groove on the boom's top face sits over the plug axis (X = 0).
    x_bed = -(p["BoomThickness"] - p["CableChannel"] / 2.0)
    return {
        "r_in": r_in, "r_out": r_out, "y_ref": y_ref, "y_drv": y_ref - moxon_e, "E": moxon_e,
        "plug_top": plug_top, "post_end": post_end, "z_mid": z_mid,
        "z_bot": z_mid + p["MoxonA"] / 2.0, "z_top": z_mid - p["MoxonA"] / 2.0,
        "plate_top": p["BackFaceZ"] - p["PlateGap"] - p["PlateThickness"],
        "x_bed": x_bed, "x_tongue": x_bed + p["TongueThickness"] / 2.0,
    }


def build_mount(p, g):
    face_z = p["BackFaceZ"] - p["PlateGap"]
    edge_y = p["LugNeckY"] - p["PlateNeckClearance"]
    # Half plate on the rear face, up to the lug neck, with the hole for the plug.
    plate = zcyl(g["r_out"], g["plate_top"], face_z).common(box(-30, 30, -30, edge_y, -40, 40))
    plate = plate.cut(zcyl(p["PlugHoleDiameter"] / 2.0, -50, 50, y=p["SmaY"]))
    # C skirt: open over the lug side so the lock marks stay visible.
    ring = zcyl(g["r_out"], g["plate_top"], p["SkirtBottomZ"]).cut(zcyl(g["r_in"], -50, 50))
    half_open = math.radians(p["SkirtOpeningAngle"] / 2.0)
    reach = 60.0
    wedge = Part.Face(Part.makePolygon([V(0, 0, -50), V(-reach * math.sin(half_open), reach * math.cos(half_open), -50),
                                        V(0, reach, -50), V(reach * math.sin(half_open), reach * math.cos(half_open), -50),
                                        V(0, 0, -50)])).extrude(V(0, 0, 100))
    ring = ring.cut(wedge)
    # Lead-in at the skirt's lower inner edge, for pushing it over the rear end.
    lead = p["SkirtLeadIn"]
    cone = Part.makeCone(g["r_in"], g["r_in"] + lead + 0.01, lead + 0.01, V(0, 0, p["SkirtBottomZ"] - lead), V(0, 0, 1))
    mount = plate.fuse(ring).cut(cone)
    # Channel for the frame's tongue, open towards -Y so the frame slides in.
    xt = g["x_tongue"]
    xc = p["TongueThickness"] / 2.0 + p["SocketClearance"]
    xo = xc + p["SocketWall"]
    near = g["y_ref"] + p["TongueWidth"] / 2.0
    far = g["y_ref"] - p["TongueWidth"] / 2.0
    block = box(xt - xo, xt + xo, -(g["r_in"] + 0.5), far - p["SocketClearance"], g["plate_top"], p["SkirtBottomZ"])
    block = block.cut(zcyl(g["r_in"], -50, 50))
    channel = box(xt - xc, xt + xc, near + p["SocketClearance"], far - 10, -50, 50)
    mount = mount.fuse(block).cut(channel)
    return mount.removeSplitter()


def build_frame(p, g):
    shapes = {}
    x_bed = g["x_bed"]  # the -X face lies on the print bed
    strip_top = x_bed + p["StripThickness"]
    boom_top = x_bed + p["BoomThickness"]
    groove_w = p["WireDiameter"] + 0.1
    x_wire = x_bed + groove_w / 2.0
    ch = p["CableChannel"]
    y_ref, y_drv, z_mid, z_top, z_bot = g["y_ref"], g["y_drv"], g["z_mid"], g["z_top"], g["z_bot"]
    half = p["StripWidth"] / 2.0

    # Thin strips along the outline, with gussets in the inner corners.
    outline = Part.makePolygon([V(x_wire, y_ref, z_bot), V(x_wire, y_drv, z_bot), V(x_wire, y_drv, z_top),
                                V(x_wire, y_ref, z_top), V(x_wire, y_ref, z_bot)])
    ring = Part.Face(outline.makeOffset2D(half, 0)).cut(Part.Face(outline.makeOffset2D(-half, 2)))
    ring.translate(V(x_bed - x_wire, 0, 0))
    frame = ring.extrude(V(p["StripThickness"], 0, 0))
    leg = p["CornerGusset"]
    yi0, yi1 = y_drv + half, y_ref - half
    zi0, zi1 = z_top + half, z_bot - half
    for cy, sy in ((yi0, 1), (yi1, -1)):
        for cz, sz in ((zi0, 1), (zi1, -1)):
            frame = frame.fuse(triangle(x_bed, strip_top, (cy, cz), (cy + sy * leg, cz), (cy, cz + sz * leg)))

    # Tongue: the reflector strip runs on below the frame, thicker, into the mount's channel.
    tw = p["TongueWidth"] / 2.0
    frame = frame.fuse(box(x_bed, x_bed + p["TongueThickness"], y_ref - tw, y_ref + tw, z_bot, p["SkirtBottomZ"]))

    # Boom along the centre line from the driven element to a post above the plug.
    post_y0 = p["SmaY"] - p["BoomWidth"] / 2.0
    post_y1 = p["SmaY"] + p["BoomWidth"] / 2.0
    bw = p["BoomWidth"] / 2.0
    frame = frame.fuse(box(x_bed, boom_top, y_drv - half, post_y1, z_mid - bw, z_mid + bw))
    frame = frame.fuse(box(x_bed, boom_top, post_y0, post_y1, z_mid, g["post_end"]))
    gl = p["GussetLeg"]
    frame = frame.fuse(triangle(x_bed, boom_top, (post_y0, z_mid + bw), (post_y0 - gl, z_mid + bw), (post_y0, z_mid + bw + gl)))
    # Feed boss: the boom widens round the ramp and the feed pocket, where the channel cuts through.
    ramp_near = y_drv + 3.0
    ramp_far = ramp_near + p["RampLength"]
    feed_end = y_drv + half + 0.3
    fb = p["FeedBossWidth"] / 2.0
    frame = frame.fuse(box(x_bed, boom_top, y_drv - half, ramp_far + 2.0, z_mid - fb, z_mid + fb))

    # Wire grooves on the bed face, interrupted at the feed and at both tail gaps. Flat ends sit
    # exactly at the wire ends, so the gaps are moulded to size.
    lift = 0.0
    b, d = p["MoxonB"], p["MoxonD"]
    gap = p["FeedGap"] / 2.0
    paths = {
        "drv_top": [(y_drv, z_mid - gap - lift), (y_drv, z_top), (y_drv + b, z_top)],
        "drv_bot": [(y_drv, z_mid + gap + lift), (y_drv, z_bot), (y_drv + b, z_bot)],
        "ref": [(y_ref - d, z_top), (y_ref, z_top), (y_ref, z_bot), (y_ref - d, z_bot)],
    }
    # The tail grooves run TailGrooveExtra past the nominal tail ends, so the cut wire, not the
    # plastic, sets the tail length; a 0.5 mm wall at least stays between facing groove ends.
    extra = min(p["TailGrooveExtra"], (p["MoxonC"] - 0.5) / 2.0)
    g["tail_groove_extra"] = extra
    grooves = {
        "drv_top": paths["drv_top"][:-1] + [(y_drv + b + extra, z_top)],
        "drv_bot": paths["drv_bot"][:-1] + [(y_drv + b + extra, z_bot)],
        "ref": [(y_ref - d - extra, z_top)] + paths["ref"][1:-1] + [(y_ref - d - extra, z_bot)],
    }
    for pts in grooves.values():
        frame = frame.cut(roofed_groove(rounded_path(pts, p["WireBendRadius"], x_wire), groove_w, x_bed))

    # Coax channel on the boom's top face, wide enough for the balun and its heat-shrink.
    cable_pts = [(p["SmaY"], g["post_end"] + 1.0), (p["SmaY"], z_mid), (ramp_far, z_mid)]
    frame = frame.cut(groove(rounded_path(cable_pts, p["CableBendRadius"], 0.0), ch, boom_top - ch, boom_top + 1))
    # Ramp: over the last RampLength mm the channel sinks so the cable reaches the gap in the
    # wire plane (its underside flush with the bed face), and the leads stay about 1 mm long.
    x_top = boom_top - ch / 2.0
    x_feed = x_bed + p["CableDiameter"] / 2.0 + 0.05
    z0 = z_mid - ch / 2.0
    ramp = Part.Face(Part.makePolygon([V(boom_top + 1, ramp_far, z0), V(x_top - ch / 2, ramp_far, z0),
                                       V(x_feed - ch / 2, ramp_near, z0), V(x_feed - ch / 2, feed_end, z0),
                                       V(boom_top + 1, feed_end, z0), V(boom_top + 1, ramp_far, z0)]))
    frame = frame.cut(ramp.extrude(V(0, 0, ch)))
    # Pocket on the wire side for the solder joints, with a separator at the feed gap.
    pocket = roofed_pocket(x_bed, p["FeedPocketDepth"], y_drv - 1.6, y_drv + 7.0, z_mid, 3.0)
    separator = box(x_bed - 2, x_bed + p["FeedPocketDepth"] + 4, y_drv - 2, y_drv + 1.2, z_mid - gap, z_mid + gap)
    frame = frame.cut(pocket.cut(separator))
    shapes["MoxonFrame"] = frame.removeSplitter()

    # Dummies: the bent wire, the coax, its balun sleeve, the SMA plug.
    wire_pts = dict(paths)
    wire_pts["drv_top"] = [(y_drv, z_mid - gap)] + paths["drv_top"][1:]
    wire_pts["drv_bot"] = [(y_drv, z_mid + gap)] + paths["drv_bot"][1:]
    wire = None
    for pts in wire_pts.values():
        piece = tube(rounded_path(pts, p["WireBendRadius"], x_wire), p["WireDiameter"])
        wire = piece if wire is None else wire.fuse(piece)
    shapes["MoxonWire"] = wire
    # Straight lengths to cut, along the wire centre line (each 90-degree bend included).
    g["cut_driven_half"] = rounded_path(wire_pts["drv_top"], p["WireBendRadius"], x_wire).Length
    g["cut_reflector"] = rounded_path(wire_pts["ref"], p["WireBendRadius"], x_wire).Length
    top_run = rounded_path([(p["SmaY"], g["plug_top"])] + cable_pts[1:], p["CableBendRadius"], x_top)
    slope = Part.LineSegment(V(x_top, ramp_far, z_mid), V(x_feed, ramp_near, z_mid)).toShape()
    tip = Part.LineSegment(V(x_feed, ramp_near, z_mid), V(x_feed, feed_end, z_mid)).toShape()
    coax_path = Part.Wire(top_run.OrderedEdges + [slope, tip])
    shapes["Coax"] = tube_edges(coax_path, p["CableDiameter"])
    s = (y_drv + p["FeedLead"] - ramp_near) / (ramp_far - ramp_near)
    start = V(x_feed + s * (x_top - x_feed), y_drv + p["FeedLead"], z_mid)
    back = rounded_path([(ramp_far, z_mid), (p["SmaY"], z_mid), (p["SmaY"], g["plug_top"])], p["CableBendRadius"], x_top)
    balun_path = trim_path(Part.Wire([Part.LineSegment(start, V(x_top, ramp_far, z_mid)).toShape()] + back.OrderedEdges),
                           p["BalunLength"])
    shapes["Balun"] = tube_edges(balun_path, p["BalunDiameter"])
    shapes["SmaPlug"] = Part.makeCylinder(p["PlugDiameter"] / 2, p["PlugLength"], V(0, p["SmaY"], p["BackFaceZ"]), V(0, 0, -1))
    end = balun_path.OrderedEdges[-1]
    g["balun_end_y"] = end.valueAt(end.LastParameter).y
    g["balun_end_z"] = end.valueAt(end.LastParameter).z
    g["coax_plug_to_feed"] = coax_path.Length
    g["cable_axis_above_wire_at_feed"] = x_feed - x_wire
    g["x_wire"] = x_wire
    return shapes


def case_end():
    case = App.openDocument(CASE)
    try:
        parts = []
        for label in ("ChassisFinal", "SleeveFinal"):
            shape = case.getObjectsByLabel(label)[0].Shape
            parts.append(shape.common(box(-25, 25, -25, 25, -25, 30)))
        return Part.makeCompound(parts)
    finally:
        App.closeDocument(case.Name)


def main():
    if os.path.exists(TARGET):
        doc = App.openDocument(TARGET)
    else:
        os.makedirs(os.path.dirname(TARGET), exist_ok=True)
        doc = App.newDocument("moxon_868_clip")
    p = sheet_values(doc)
    g = layout(p)
    shapes = {"ClipMount": build_mount(p, g)}
    shapes.update(build_frame(p, g))
    if not doc.getObjectsByLabel("CaseEnd"):
        shapes["CaseEnd"] = case_end()
    for label, shape in shapes.items():
        found = doc.getObjectsByLabel(label)
        obj = found[0] if found else doc.addObject("Part::Feature", label)
        obj.Label = label
        obj.Shape = shape
    doc.recompute()
    for label in ("ClipMount", "MoxonFrame"):
        part = doc.getObjectsByLabel(label)[0].Shape
        assert part.isValid() and len(part.Solids) == 1, (label, part.isValid(), len(part.Solids))
    if doc.FileName:
        doc.save()
    else:
        doc.saveAs(TARGET)
    App.closeDocument(doc.Name)
    print("BUILD_CLIP_CHECK=" + repr({k: round(v, 2) for k, v in g.items()}))


main()
