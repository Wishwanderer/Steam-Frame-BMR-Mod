"""Printed parts for the Steam Frame + Valve Index BMR strap mod.

All parts are built with CadQuery from the values in params.py.
Each function returns a cq.Workplane in its print orientation (flat face on Z=0).

Design summary (see docs/design-notes.md):
- side_adapter_outer / side_adapter_inner: clamp onto the Steam Frame's fabric band
  near the front ring (no cutting) and carry the Valve Index strap end on a socket
  re-modelled from Project Beyondex, with two pogo pins for the speaker contacts.
- rear_saddle: one curved shell concentric with the back of the Frame's rear pod. The
  battery cartridge drops into a pocket in the middle, flush with the outer surface;
  the two wings either side hold the electronics. Held by hook-and-loop straps.
- cartridge_shell / cartridge_lid: swappable 2S battery cartridge, two cells upright,
  male XT30 in the floor.

v2 (slim): every rear face follows the pod's curve, so the module adds about 29 mm
behind the pod instead of a 41 mm box, and the side adapters are 15 mm thick instead of 19.
"""
import cadquery as cq
import params as P


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _rounded_box(x, y, z, r):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).edges("|Z").fillet(r)


# ---------------------------------------------------------------------------
# Index strap end socket (derived from Project Beyondex, CC BY-NC-SA 4.0)
# ---------------------------------------------------------------------------
def index_socket(disc_d=None, key_w=None, screw_d=None):
    """Disc that the Index strap end bolts onto. Origin = pivot centre, base at Z=0.
    disc_d, key_w and screw_d override SOCK_DISC_D, SOCK_KEY_W and SOCK_SCREW_D (size ladders)."""
    disc_d = P.SOCK_DISC_D if disc_d is None else disc_d
    key_w = P.SOCK_KEY_W if key_w is None else key_w
    screw_d = P.SOCK_SCREW_D if screw_d is None else screw_d
    disc = cq.Workplane("XY").circle(disc_d / 2).extrude(P.SOCK_DISC_H)
    # flat on the -X side (Beyondex geometry)
    disc = disc.cut(
        cq.Workplane("XY").center(-P.SOCK_FLAT - 10, 0).rect(20, 40).extrude(P.SOCK_DISC_H)
    )
    keys = (
        cq.Workplane("XY")
        .workplane(offset=P.SOCK_DISC_H)
        .pushPoints([(0, P.SOCK_KEY_OFFSET), (0, -P.SOCK_KEY_OFFSET)])
        .slot2D(key_w, P.SOCK_KEY_H)
        .extrude(P.SOCK_KEY_TALL)
    )
    s = disc.union(keys)
    top = P.SOCK_DISC_H + P.SOCK_KEY_TALL
    # centre screw with counterbore from below
    s = s.cut(cq.Workplane("XY").circle(screw_d / 2).extrude(top))
    s = s.cut(cq.Workplane("XY").circle(P.SOCK_SCREW_CB_D / 2).extrude(P.SOCK_SCREW_CB_DEPTH))
    # pogo pins through the -Y key
    pogo = [(-P.POGO_PITCH / 2, -P.POGO_OFFSET), (P.POGO_PITCH / 2, -P.POGO_OFFSET)]
    s = s.cut(cq.Workplane("XY").pushPoints(pogo).circle(P.POGO_D / 2).extrude(top))
    s = s.cut(cq.Workplane("XY").pushPoints(pogo).circle(P.POGO_CB_D / 2).extrude(P.SOCK_DISC_H))
    return s


def index_washer():
    """Backing washer with an M2.5 heat-set insert (as in Beyondex)."""
    w = cq.Workplane("XY").circle(12.25).extrude(2.0)
    w = w.cut(cq.Workplane("XY").circle(P.M25_INSERT_D / 2).extrude(2.0))
    return w.edges(">Z or <Z").chamfer(0.4)


# ---------------------------------------------------------------------------
# Band clamp + side adapter (v2: slim, soft outline)
# ---------------------------------------------------------------------------
def _clamp_dims():
    band_h = P.BAND_HEIGHT + 2 * P.CLEARANCE
    h = band_h + 2 * P.CLAMP_RAIL
    screw_y = band_h / 2 + P.CLAMP_RAIL / 2
    screw_x = P.CLAMP_LEN / 2 - 7
    screws = [(sx, sy) for sx in (-screw_x, screw_x) for sy in (-screw_y, screw_y)]
    return band_h, h, screws


def _soft_fillet(wp, sel, r):
    try:
        return wp.edges(sel).fillet(r)
    except Exception:
        try:
            return wp.edges(sel).fillet(r * 0.5)
        except Exception:
            return wp


def side_adapter_outer(side="R"):
    """Outer clamp plate + tapered boss + Index socket. Printed socket-up.

    Local frame: X = along the band, Y = up, Z = outward from the head. The band sits
    against Z=0. Rails above and below the band take M2.5 heat-set inserts.
    """
    band_h, h, screws = _clamp_dims()
    gap = P.BAND_THICK - P.BAND_SQUEEZE
    body = cq.Workplane("XY").rect(P.CLAMP_LEN, h).extrude(gap + P.CLAMP_OUTER_T) \
        .edges("|Z").fillet(P.CLAMP_CORNER_R)
    body = body.cut(cq.Workplane("XY").rect(P.CLAMP_LEN + 2, band_h).extrude(gap))
    body = _soft_fillet(body, ">Z", 1.6)
    # grip ridges across the band face
    for i in range(-3, 4):
        body = body.union(
            cq.Workplane("XY").workplane(offset=gap - 0.4).center(i * 4.5, 0).rect(0.9, band_h - 2).extrude(0.4)
        )
    body = body.cut(
        cq.Workplane("XY").pushPoints(screws).circle(P.M25_INSERT_D / 2).extrude(gap + P.CLAMP_OUTER_T - 0.8)
    )
    # tapered boss blending into the plate, then the socket
    sx, sy = P.SOCKET_OFFSET_ALONG, P.SOCKET_OFFSET_UP
    z0 = gap + P.CLAMP_OUTER_T
    boss = cq.Workplane("XY").workplane(offset=z0 - 0.01).center(sx, sy).circle(12.5) \
        .workplane(offset=P.SOCKET_STANDOFF + 0.01).circle(P.SOCK_DISC_D / 2 + 0.6).loft()
    body = body.union(boss)
    sock = index_socket().rotate((0, 0, 0), (0, 0, 1), P.SOCKET_ROTATION)
    if side == "L":
        sock = sock.mirror("XZ")
    body = body.union(sock.translate((sx, sy, z0 + P.SOCKET_STANDOFF)))
    # wire channel: under the pogo counterbores, through the boss, out of the lower rail edge
    pogo_y = -P.POGO_OFFSET if side == "R" else P.POGO_OFFSET
    chan = (
        cq.Workplane("XY").workplane(offset=z0 + 0.6).center(sx, sy + pogo_y)
        .rect(P.POGO_PITCH + 3.0, 3.0).extrude(P.SOCKET_STANDOFF + 0.5)
    )
    y_from = sy + pogo_y
    y_to = -h / 2 - 2
    exit_ = (
        cq.Workplane("XY").workplane(offset=z0 - 1.6)
        .center(sx + 6, (y_from + y_to) / 2).rect(2.6, abs(y_from - y_to)).extrude(2.2)
    )
    link = cq.Workplane("XY").workplane(offset=z0 - 1.6).center(sx + 3, y_from).rect(8, 2.6).extrude(4.0)
    body = body.cut(chan).cut(exit_).cut(link)
    if side == "L":
        body = body.mirror("YZ")
    return body


def side_adapter_inner():
    """Thin inner plate (head side). Countersunk M2.5 screws go through it into the outer plate."""
    band_h, h, screws = _clamp_dims()
    plate = cq.Workplane("XY").rect(P.CLAMP_LEN, h).extrude(P.CLAMP_INNER_T).edges("|Z").fillet(P.CLAMP_CORNER_R)
    plate = plate.cut(cq.Workplane("XY").pushPoints(screws).circle(P.M25_CLEAR / 2).extrude(P.CLAMP_INNER_T))
    for pt in screws:
        cone = cq.Solid.makeCone(P.M25_CSK_D / 2, P.M25_CLEAR / 2, (P.M25_CSK_D - P.M25_CLEAR) / 2,
                                 pnt=cq.Vector(pt[0], pt[1], 0))
        plate = plate.cut(cq.Workplane().add(cone))
    for i in range(-3, 4):
        plate = plate.union(
            cq.Workplane("XY").workplane(offset=P.CLAMP_INNER_T).center(i * 4.5 + 2.25, 0)
            .rect(0.9, band_h - 2).extrude(0.4)
        )
    return _soft_fillet(plate, "<Z", 0.8)


# ---------------------------------------------------------------------------
# Curved geometry around the rear pod (Valve CAD frame: X across, Y up, Z forward)
# ---------------------------------------------------------------------------
import math

ZC = P.POD_BACK_Z + P.POD_BACK_R            # the pod back cylinder's axis (vertical, at x = 0)
R_IN = P.POD_BACK_R + P.SADDLE_GAP          # module inner face
R_CAV = R_IN + P.MOD_INNER_WALL             # pocket / wing inner face
CART_DEPTH = P.CELL_D + 2 * P.CLEARANCE + 2 * P.CART_WALL
R_C0 = R_CAV + P.CLEARANCE                  # cartridge inner face
R_OUT = R_C0 + CART_DEPTH                   # cartridge outer face = module outer face
R_REF = (R_IN + R_OUT) / 2                  # arc lengths below are measured at this radius
R_TONGUE = (R_C0 + R_OUT) / 2


def _pt(r, a):
    """Point in the XZ plane at radius r, angle a (radians, 0 = straight back)."""
    return (r * math.sin(a), ZC - r * math.cos(a))


def sector(r0, r1, a0, a1, y0, y1):
    """Solid between radii r0..r1, angles a0..a1, heights y0..y1."""
    pl = cq.Plane(origin=(0, y0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))  # local (u, v) -> (u, y0, -v)
    L = lambda r, a: (_pt(r, a)[0], -_pt(r, a)[1])
    am = (a0 + a1) / 2
    w = (cq.Workplane(pl).moveTo(*L(r0, a0)).lineTo(*L(r1, a0))
         .threePointArc(L(r1, am), L(r1, a1)).lineTo(*L(r0, a1))
         .threePointArc(L(r0, am), L(r0, a0)).close())
    return w.extrude(y1 - y0)


def _ang(w, r=R_REF):
    return w / r


# cartridge cross-section
CELL_HALF = P.CELL_D + P.CELL_GAP / 2                      # half chord of the cell pair
CART_HALF = CELL_HALF + P.CLEARANCE + P.CART_WALL          # outer half width (arc at R_REF)
POCKET_HALF = CART_HALF + P.CLEARANCE
WING_A0 = POCKET_HALF + P.MOD_DIVIDER
WING_A1 = WING_A0 + P.WING_IN_W
MOD_HALF = WING_A1 + P.MOD_END_WALL
CART_H = P.CART_FLOOR + P.BMS_BAY + P.CELL_L + P.STRIP_BAY + 0.5
CART_Y0 = P.MOD_Y0 + P.MOD_FLOOR_H
MOD_Y1 = CART_Y0 + CART_H + P.CART_LID_T


def cartridge_dims():
    return 2 * CART_HALF, CART_H + P.CART_LID_T, CART_DEPTH


def _tongues(extra=0.0, y0=0.0, y1=1.0):
    """Guide tongues on both sides of the cartridge (or the grooves for them, with extra)."""
    out = []
    for s in (-1, 1):
        a_edge = s * _ang(CART_HALF, R_TONGUE)
        a_tip = s * _ang(CART_HALF + P.TONGUE_H + extra, R_TONGUE)
        a0, a1 = sorted((a_edge - s * 0.01, a_tip))
        out.append(sector(R_TONGUE - P.TONGUE_W / 2 - extra, R_TONGUE + P.TONGUE_W / 2 + extra, a0, a1, y0, y1))
    return out


def cartridge_shell(print_orient=True):
    """Curved sleeve, open at the top, two 21700s standing upright side by side.
    BMS and the male XT30 sit in the bay under the cells; the XT30 shroud is flush
    with the floor so it plugs onto the dock's female as the cartridge drops in."""
    y0, y1 = CART_Y0, CART_Y0 + CART_H
    ah = _ang(CART_HALF, (R_C0 + R_OUT) / 2)
    shell = sector(R_C0, R_OUT, -ah, ah, y0, y1)
    ri, ro = R_C0 + P.CART_WALL, R_OUT - P.CART_WALL
    ahi = _ang(CART_HALF - P.CART_WALL, (ri + ro) / 2)
    shell = shell.cut(sector(ri, ro, -ahi, ahi, y0 + P.CART_FLOOR, y1 + 1))
    for t in _tongues(0.0, y0 + 2, y1 - 2):
        shell = shell.union(t)
    # cell locating ribs at two heights
    r_cell = (ri + ro) / 2
    for yy in (y0 + P.CART_FLOOR + P.BMS_BAY, y0 + P.CART_FLOOR + P.BMS_BAY + P.CELL_L * 0.6):
        rib = sector(ri - 0.01, ro + 0.01, -ahi, ahi, yy - 1.0, yy + 1.0)
        for s in (-1, 1):
            a = s * _ang(P.CELL_D / 2 + P.CELL_GAP / 2, r_cell)
            x, z = _pt(r_cell, a)
            rib = rib.cut(cq.Workplane().add(cq.Solid.makeCylinder(P.CELL_D / 2 + 0.25, 4, cq.Vector(x, yy - 2, z), cq.Vector(0, 1, 0))))
        shell = shell.union(rib)
    # male XT30 through the floor, at the middle
    xc, zc = _pt(r_cell, 0)
    shell = shell.cut(cq.Workplane().add(cq.Solid.makeBox(P.XT30_W + P.TIGHT, P.CART_FLOOR + 2, P.XT30_H + P.TIGHT,
                                                          cq.Vector(xc - (P.XT30_W + P.TIGHT) / 2, y0 - 1, zc - (P.XT30_H + P.TIGHT) / 2))))
    # detent dimples on both sides near the top: the module's sprung fingers click into them
    for sd in (-1, 1):
        x, z = _pt(R_OUT - 5, sd * _ang(CART_HALF, R_OUT - 5))
        shell = shell.cut(cq.Workplane().add(cq.Solid.makeSphere(1.5, cq.Vector(x, y1 - 8, z))))
    # lid screw bosses in the four corners of the cell bay
    bosses = []
    for s in (-1, 1):
        for rr in (ri + 2.4, ro - 2.4):
            a = s * _ang(CART_HALF - P.CART_WALL - 2.4, rr)
            x, z = _pt(rr, a)
            b = cq.Solid.makeCylinder(2.4, 12, cq.Vector(x, y1 - 12, z), cq.Vector(0, 1, 0))
            h = cq.Solid.makeCylinder(0.85, 10, cq.Vector(x, y1 - 10, z), cq.Vector(0, 1, 0))
            shell = shell.union(cq.Workplane().add(b)).cut(cq.Workplane().add(h))
            bosses.append((x, z))
    shell = _soft_fillet(shell, "|Y", 1.2)
    if not print_orient:
        return shell
    return shell.translate((0, -y0, 0)).rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, 0))


def _lid_points():
    ri, ro = R_C0 + P.CART_WALL, R_OUT - P.CART_WALL
    pts = []
    for s in (-1, 1):
        for rr in (ri + 2.4, ro - 2.4):
            pts.append(_pt(rr, s * _ang(CART_HALF - P.CART_WALL - 2.4, rr)))
    return pts


def cartridge_lid(print_orient=True):
    """Top cap with a finger pull. Four M2 x 6 self-tapping screws."""
    y1 = CART_Y0 + CART_H
    ah = _ang(CART_HALF, (R_C0 + R_OUT) / 2)
    lid = sector(R_C0, R_OUT, -ah, ah, y1, y1 + P.CART_LID_T)
    for x, z in _lid_points():
        lid = lid.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.15, 5, cq.Vector(x, y1 - 1, z), cq.Vector(0, 1, 0))))
    # finger pull: a low ridge across the outer edge
    lid = lid.union(sector(R_OUT - 4.0, R_OUT, -ah * 0.6, ah * 0.6, y1 + P.CART_LID_T - 0.01, y1 + P.CART_LID_T + 3.0))
    # vents
    for i in range(-3, 4):
        x, z = _pt((R_C0 + R_OUT) / 2 - 2, _ang(i * 5.5, R_REF))
        lid = lid.cut(cq.Workplane().add(cq.Solid.makeBox(2.0, 6, 9, cq.Vector(x - 1, y1 - 1, z - 4.5))))
    lid = _soft_fillet(lid, ">Y", 0.8)
    if not print_orient:
        return lid
    return lid.translate((0, -y1, 0)).rotate((0, 0, 0), (1, 0, 0), 90)


# ---------------------------------------------------------------------------
# Rear module: curved shell with the cartridge pocket and two electronics wings
# ---------------------------------------------------------------------------
def _load_pod():
    import gzip, os, shutil, tempfile
    here = os.path.dirname(__file__)
    gz = os.path.join(here, "..", "reference", "valve", "rear_pod.step.gz")
    tmp = os.path.join(tempfile.gettempdir(), "sf_rear_pod.step")
    if not os.path.exists(tmp):
        with gzip.open(gz, "rb") as f, open(tmp, "wb") as o:
            shutil.copyfileobj(f, o)
    return cq.importers.importStep(tmp)


def rear_saddle(print_orient=True):
    """The rear module. Built in Valve CAD coordinates; printed upright (Y up)."""
    y0, y1 = P.MOD_Y0, MOD_Y1
    A = lambda w, r=R_REF: _ang(w, r)
    body = sector(R_IN, R_OUT, -A(MOD_HALF), A(MOD_HALF), y0, y1)
    # cartridge pocket, open at the top and through the outer face
    body = body.cut(sector(R_CAV, R_OUT + 1, -A(POCKET_HALF), A(POCKET_HALF), CART_Y0, y1 + 1))
    for g in _tongues(P.RAIL_CLEAR, CART_Y0, y1 + 1):
        body = body.cut(g)
    # wings: open on the outer face under a lid rebate
    for s in (-1, 1):
        a0, a1 = sorted((s * A(WING_A0), s * A(WING_A1)))
        body = body.cut(sector(R_CAV, R_OUT - P.WING_LID_T, a0, a1, y0 + 2.0, y1 - 2.0))
        b0, b1 = sorted((s * A(WING_A0 - 0.8), s * A(WING_A1 + 0.8)))
        body = body.cut(sector(R_OUT - P.WING_LID_T, R_OUT + 1, b0, b1, y0 + 1.2, y1 - 1.2))
        # lid screw lands in the wing corners
        for yy in (y0 + 2.0, y1 - 2.0 - 6.0):
            for aa in (a0, a1 - A(6.0)):
                land = sector(R_OUT - P.WING_LID_T - 6, R_OUT - P.WING_LID_T, aa, aa + A(6.0), yy, yy + 6.0)
                body = body.union(land)
        # cable exits: low in the end wall (USB-C to the Frame, speaker leads forward)
        ae = s * A(MOD_HALF - P.MOD_END_WALL / 2)
        x, z = _pt((R_CAV + R_OUT) / 2 - 3, ae)
        body = body.cut(cq.Workplane().add(cq.Solid.makeBox(8, 7, 12, cq.Vector(x - 4, y0 + 4, z - 6))))
        # strap ear with a slot for a 20 mm hook-and-loop strap
        e0, e1 = sorted((s * A(MOD_HALF - 0.5), s * A(MOD_HALF + P.EAR_LEN)))
        ym = (y0 + y1) / 2
        ear = sector(R_IN, R_IN + 7.0, e0, e1, ym - P.STRAP_SLOT_W / 2 - 4, ym + P.STRAP_SLOT_W / 2 + 4)
        sa0, sa1 = sorted((s * A(MOD_HALF + 2.0, R_IN + 3.5), s * A(MOD_HALF + 2.0 + P.STRAP_SLOT_T, R_IN + 3.5)))
        ear = ear.cut(sector(R_IN - 1, R_IN + 8, sa0, sa1, ym - P.STRAP_SLOT_W / 2, ym + P.STRAP_SLOT_W / 2))
        body = body.union(ear)
    # floor: female XT30 standing XT30_PROUD above the floor, wire tunnels to both wings
    r_cell = (R_C0 + P.CART_WALL + R_OUT - P.CART_WALL) / 2
    xc, zc = _pt(r_cell, 0)
    w, d = P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE
    body = body.cut(cq.Workplane().add(cq.Solid.makeBox(w, P.XT30_LEN - P.XT30_PROUD, d,
                                                        cq.Vector(xc - w / 2, CART_Y0 - (P.XT30_LEN - P.XT30_PROUD), zc - d / 2))))
    tunnel = sector(r_cell - 3, r_cell + 3, -A(WING_A0 + 4), A(WING_A0 + 4), y0 + 3.0, y0 + 8.0)
    body = body.cut(tunnel)
    # detent: a sprung finger in each divider with a bump that clicks into the cartridge
    for sd in (-1, 1):
        a_slot = sd * A(POCKET_HALF + 1.6)
        x, z = _pt(R_OUT - 4.5, a_slot)
        n = cq.Vector(math.cos(a_slot), 0, math.sin(a_slot))      # tangential direction
        slot = cq.Solid.makeBox(1.0, 16, 9, cq.Vector(-0.5, 0, -4.5))
        slot = slot.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -math.degrees(a_slot)).translate(cq.Vector(x, y1 - 16, z))
        body = body.cut(cq.Workplane().add(slot))
        xb, zb = _pt(R_OUT - 5, sd * A(POCKET_HALF, R_OUT - 5))
        bump = cq.Solid.makeSphere(1.2, cq.Vector(xb, CART_Y0 + CART_H - 8, zb))
        body = body.union(cq.Workplane().add(bump))
    body = _soft_fillet(body, "|Y and (not <Y) and (not >Y)", 3.0)
    # relief where the pod's sides leave the fitted cylinder (from Valve's STEP)
    shell = _load_pod().solids().vals()[0]
    for dz in (0.0, -0.6, -1.2):
        body = body.cut(cq.Workplane().add(shell.translate(cq.Vector(0, 0, dz))))
    if not print_orient:
        return body
    return body.translate((0, -y0, 0)).rotate((0, 0, 0), (1, 0, 0), 90)


def epod_lid(side="R", print_orient=True):
    """Curved lid for one electronics wing (vented)."""
    y0, y1 = P.MOD_Y0, MOD_Y1
    s = 1 if side == "R" else -1
    A = lambda w, r=R_REF: _ang(w, r)
    b0, b1 = sorted((s * A(WING_A0 - 0.8 + P.CLEARANCE / 2), s * A(WING_A1 + 0.8 - P.CLEARANCE / 2)))
    lid = sector(R_OUT - P.WING_LID_T, R_OUT, b0, b1, y0 + 1.2 + P.CLEARANCE / 2, y1 - 1.2 - P.CLEARANCE / 2)
    a0, a1 = sorted((s * A(WING_A0), s * A(WING_A1)))
    for yy in (y0 + 5.0, y1 - 5.0):
        for aa in (a0 + A(3.0), a1 - A(3.0)):
            x, z = _pt(R_OUT - 4, aa)
            d = cq.Vector(math.sin(aa), 0, -math.cos(aa))        # radial, outward
            lid = lid.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.2, 8, cq.Vector(x, yy, z), d)))
    # vent slots
    for i in range(6):
        yy = y0 + 20 + i * 9
        for k in (-1, 0, 1):
            x, z = _pt(R_OUT, (a0 + a1) / 2 + A(k * 10))
            lid = lid.cut(cq.Workplane().add(cq.Solid.makeBox(6, 2.0, 6, cq.Vector(x - 3, yy, z - 3))))
    if not print_orient:
        return lid
    return lid.translate((0, -y0, 0)).rotate((0, 0, 0), (1, 0, 0), 90)


def charging_dock(print_orient=True):
    """Desk charging dock: the same curved pocket and floor XT30 as the headset module,
    standing on a flat foot, with a second PD board in a box behind it."""
    y0 = P.MOD_Y0
    A = lambda w, r=R_REF: _ang(w, r)
    half = POCKET_HALF + P.MOD_DIVIDER
    body = sector(R_IN, R_OUT, -A(half), A(half), y0, CART_Y0 + 30)
    body = body.cut(sector(R_CAV, R_OUT + 1, -A(POCKET_HALF), A(POCKET_HALF), CART_Y0, CART_Y0 + 31))
    for g in _tongues(P.RAIL_CLEAR, CART_Y0, CART_Y0 + 31):
        body = body.cut(g)
    r_cell = (R_C0 + P.CART_WALL + R_OUT - P.CART_WALL) / 2
    xc, zc = _pt(r_cell, 0)
    w, d = P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE
    body = body.cut(cq.Workplane().add(cq.Solid.makeBox(w, P.XT30_LEN - P.XT30_PROUD, d,
                                                        cq.Vector(xc - w / 2, CART_Y0 - (P.XT30_LEN - P.XT30_PROUD), zc - d / 2))))
    # foot and PD board box on the inner (concave) side
    bb = body.val().BoundingBox()
    bx, bz = P.CDOCK_BOARD_X + 2 * 1.8, P.CDOCK_BOARD_Y + 2 * 1.8
    zin = ZC - R_IN
    foot = cq.Workplane().add(cq.Solid.makeBox(max(bb.xlen, bx) + 8, 3.0, (bb.zmax - bb.zmin) + bz + 6,
                                               cq.Vector(-(max(bb.xlen, bx) + 8) / 2, y0 - 3.0, bb.zmin - 2)))
    box = cq.Workplane().add(cq.Solid.makeBox(bx, P.CDOCK_BOARD_Z + 2, bz, cq.Vector(-bx / 2, y0, zin + 1)))
    box = box.cut(cq.Workplane().add(cq.Solid.makeBox(P.CDOCK_BOARD_X, P.CDOCK_BOARD_Z + 3, P.CDOCK_BOARD_Y,
                                                      cq.Vector(-P.CDOCK_BOARD_X / 2, y0, zin + 2.8))))
    box = box.cut(cq.Workplane().add(cq.Solid.makeBox(12, 7, 4, cq.Vector(-6, y0 + 3, zin + bz - 1))))
    body = body.union(foot).union(box)
    # lead from the XT30 to the board box
    body = body.cut(cq.Workplane().add(cq.Solid.makeBox(6, 6, 30, cq.Vector(xc - 3, y0 + 1, zc - 2))))
    if not print_orient:
        return body
    return body.translate((0, -(y0 - 3.0), 0)).rotate((0, 0, 0), (1, 0, 0), 90)


# ---------------------------------------------------------------------------
# Test coupons: print these first
# ---------------------------------------------------------------------------
def coupon_socket():
    """Just the Index socket on a thin base: checks the fit to the Index strap end."""
    base = _rounded_box(26, 26, 2.0, 3)
    return base.union(index_socket().translate((0, 0, 2.0)))


def coupon_band_clamp():
    """Short band clamp section: checks the grip on the Frame band."""
    band_h = P.BAND_HEIGHT + 2 * P.CLEARANCE
    h = band_h + 2 * P.CLAMP_RAIL
    gap = P.BAND_THICK - P.BAND_SQUEEZE
    plate = _rounded_box(14, h, 2.0, 2).translate((0, 0, gap))
    rails = cq.Workplane("XY").pushPoints([(0, band_h / 2 + P.CLAMP_RAIL / 2), (0, -(band_h / 2 + P.CLAMP_RAIL / 2))]) \
        .rect(14, P.CLAMP_RAIL).extrude(gap)
    return plate.union(rails)


def coupon_pod_profile():
    """10 mm tall strip of the module's pod-facing curve: hold it against the back of the
    Frame's rear pod to check POD_BACK_R before printing the module."""
    s = sector(R_IN, R_IN + 4.0, -_ang(MOD_HALF), _ang(MOD_HALF), 0, 10)
    return s.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, 0))


def coupon_cart_rail():
    """20 mm slice of the pocket, tongues and grooves: checks the cartridge slide fit."""
    y0 = CART_Y0
    A = lambda w, r=R_REF: _ang(w, r)
    half = POCKET_HALF + P.MOD_DIVIDER
    dock = sector(R_IN, R_OUT, -A(half), A(half), y0, y0 + 20)
    dock = dock.cut(sector(R_CAV, R_OUT + 1, -A(POCKET_HALF), A(POCKET_HALF), y0 - 1, y0 + 21))
    for g in _tongues(P.RAIL_CLEAR, y0 - 1, y0 + 21):
        dock = dock.cut(g)
    return dock.translate((0, -y0, 0)).rotate((0, 0, 0), (1, 0, 0), 90)


def coupon_xt30():
    """XT30 pocket test, both the tight (cartridge) and clearance (dock) cut-outs."""
    b = _rounded_box(34, 14, 6.0, 2)
    b = b.cut(cq.Workplane("XY").center(-8, 0).rect(P.XT30_W + P.TIGHT, P.XT30_H + P.TIGHT).extrude(6.0))
    b = b.cut(cq.Workplane("XY").center(8, 0).rect(P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE).extrude(6.0))
    return b


# ---------------------------------------------------------------------------
# Size ladders: several labelled variants of one value side by side, so the VERIFY
# values can be found by trial fit instead of calipers. Smallest value is always on
# the left (-X) as exported. Ranges live in params.py (LADDER_*).
# ---------------------------------------------------------------------------
def _fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if v < 1 else f"{v:.1f}" if v < 50 else f"R{v:.0f}"


def _engrave(wp, text, x, y, z_top, size=3.0, depth=0.6, angle=0.0):
    """Cut a text label into the face at height z_top, centred on (x, y)."""
    t = (cq.Workplane("XY").text(text, size, depth + 0.01, halign="center", valign="center", kind="bold")
         .rotate((0, 0, 0), (0, 0, 1), angle).translate((x, y, z_top - depth)))
    return wp.cut(t)


def _row_x(n, pitch):
    return [(i - (n - 1) / 2) * pitch for i in range(n)]


def _socket_ladder(values, which, pitch):
    base_t, depth = 2.0, 30.0
    n = len(values)
    base = _rounded_box(n * pitch + 4, depth, base_t, 3)
    xs = _row_x(n, pitch)
    for x, v in zip(xs, values):
        base = base.union(index_socket(**{which: v}).translate((x, 4.0, base_t)))
        base = _engrave(base, _fmt(v), x, -depth / 2 + 3.6, base_t, size=3.2)
    return base


def coupon_socket_key_ladder():
    """Index socket with five key widths (LADDER_SOCK_KEY_W). Pick the one whose keys
    drop into the strap end with no rattle and no forcing -> SOCK_KEY_W."""
    return _socket_ladder(P.LADDER_SOCK_KEY_W, "key_w", 21.0)


def coupon_socket_disc_ladder():
    """Index socket with five disc diameters (LADDER_SOCK_DISC_D). Pick the largest that
    still seats fully in the strap end -> SOCK_DISC_D."""
    return _socket_ladder(P.LADDER_SOCK_DISC_D, "disc_d", 20.0 + max(P.LADDER_SOCK_DISC_D) - 16.5)


def coupon_m25_hole_ladder():
    """Back row: M2.5 clearance holes (LADDER_M25_CLEAR), the strap screw should pass
    freely -> M25_CLEAR. Front row: heat-set insert holes (LADDER_M25_INSERT), the insert
    should melt in straight and not spin -> M25_INSERT_D."""
    t, pitch = 5.0, 10.0
    rows = [(P.LADDER_M25_CLEAR, 8.0), (P.LADDER_M25_INSERT, -8.0)]
    n = max(len(r[0]) for r in rows)
    b = _rounded_box(n * pitch + 4, 36, t, 3)
    for vals, y in rows:
        for x, v in zip(_row_x(len(vals), pitch), vals):
            b = b.cut(cq.Workplane("XY").center(x, y + 2.5).circle(v / 2).extrude(t))
            b = _engrave(b, _fmt(v), x, y - 3.6, t, size=2.6, depth=0.5)
    return b


def coupon_band_slot_ladder():
    """Block with five slots (LADDER_BAND_SLOT) cut in from the back edge, each 15 mm deep
    and 10 mm long along the band. Push the Frame band edge into each: the slot that
    grips firmly without creasing the band is the clamp gap you want
    (BAND_THICK - BAND_SQUEEZE). Use the feeler comb for BAND_THICK itself."""
    vals = P.LADDER_BAND_SLOT
    h, depth, slot_d, pitch = 10.0, 24.0, 15.0, 4.0 + max(vals) + 4.0
    n = len(vals)
    b = _rounded_box(n * pitch + 4, depth, h, 2)
    for x, v in zip(_row_x(n, pitch), vals):
        b = b.cut(cq.Workplane("XY").center(x, depth / 2 - slot_d / 2 + 0.5).rect(v, slot_d + 1).extrude(h))
        b = _engrave(b, _fmt(v), x, -depth / 2 + 3.6, h, size=3.0, depth=0.6)
    return b


def feeler_comb():
    """Flat comb with slots from FEELER_MIN to FEELER_MAX in FEELER_STEP steps. Slide the
    band (or anything thin) into the slots: the narrowest one it enters with light drag
    is its thickness. Check the comb first against a coin of known thickness (see the
    print guide), since printed slots often come out a little narrow."""
    n = int(round((P.FEELER_MAX - P.FEELER_MIN) / P.FEELER_STEP)) + 1
    vals = [round(P.FEELER_MIN + i * P.FEELER_STEP, 2) for i in range(n)]
    tooth, t, slot_d, spine = 3.5, 3.0, 10.0, 12.0
    xs, x = [], 0.0
    for v in vals:
        x += tooth + v / 2
        xs.append(x)
        x += v / 2
    length = x + tooth
    depth = spine + slot_d
    b = cq.Workplane("XY").box(length, depth, t, centered=False).translate((0, -spine, 0))
    b = b.edges("|Z").fillet(1.5)
    for xc, v in zip(xs, vals):
        b = b.cut(cq.Workplane("XY").center(xc, slot_d / 2 + 0.5).rect(v, slot_d + 1).extrude(t))
        b = _engrave(b, f"{v:.1f}", xc, -spine / 2, t, size=2.6, depth=0.5, angle=90)
    return b.translate((-length / 2, spine / 2 - slot_d / 2, 0))


def coupon_pod_gauges():
    """Concentric arc gauges, one per LADDER_POD_R, each with its concave face at exactly
    that radius (no air gap). Hold each against the back of the Frame's rear pod, centred:
    if it rocks on the middle the gauge radius is too big; if it touches only at its ends
    it is too small. The one that touches along its whole length -> POD_BACK_R."""
    out = None
    t, h = 4.0, 10.0
    for r in P.LADDER_POD_R:
        a = P.POD_GAUGE_ARC / r / 2
        P1 = lambda rr, aa: (rr * math.sin(aa), -rr * math.cos(aa))
        arc = (cq.Workplane("XY").moveTo(*P1(r, -a)).lineTo(*P1(r + t, -a))
               .threePointArc(P1(r + t, 0), P1(r + t, a)).lineTo(*P1(r, a))
               .threePointArc(P1(r, 0), P1(r, -a)).close().extrude(h))
        arc = _engrave(arc, _fmt(r), 0, -(r + t / 2), h, size=2.4, depth=0.5)
        out = arc if out is None else out.add(arc.vals())
    bb = cq.Compound.makeCompound(out.vals()).BoundingBox()
    return out.translate((0, -(bb.ymin + bb.ymax) / 2, 0))


def coupon_rail_ladder():
    """Five short groove blocks (LADDER_RAIL_CLEAR) plus a loose tongue key with the
    cartridge's tongue profile (TONGUE_W x TONGUE_H). Slide the key through each groove,
    both printed upright like the real parts: pick the tightest that slides smoothly with
    no wobble -> RAIL_CLEAR. The grooves are straight; the real ones curve at about 110 mm
    radius, which makes no practical difference over a 3 mm tongue."""
    vals = P.LADDER_RAIL_CLEAR
    base_t, blk_w, blk_d, blk_h, pitch = 2.0, 12.0, 10.0, 15.0, 15.0
    n = len(vals)
    strip_d = blk_d + 9.0
    b = _rounded_box(n * pitch + 4, strip_d, base_t, 2)
    yb = strip_d / 2 - blk_d / 2                     # block centre (back of the strip)
    for x, c in zip(_row_x(n, pitch), vals):
        blk = cq.Workplane("XY").box(blk_w, blk_d, blk_h, centered=(True, True, False)).translate((x, yb, 0))
        b = b.union(blk)
        gw, gd = P.TONGUE_W + 2 * c, P.TONGUE_H + c
        b = b.cut(cq.Workplane("XY").center(x, yb + blk_d / 2 - gd / 2 + 0.5).rect(gw, gd + 1).extrude(blk_h + 1))
        b = _engrave(b, _fmt(c), x, -strip_d / 2 + 3.6, base_t, size=2.6, depth=0.5)
    # loose tongue key, in front of the strip
    key = cq.Workplane("XY").box(10.0, 6.0, 25.0, centered=(True, True, False))
    key = key.union(cq.Workplane("XY").center(0, 3.0 + P.TONGUE_H / 2 - 0.01).rect(P.TONGUE_W, P.TONGUE_H + 0.02).extrude(25.0))
    key = key.translate((0, -strip_d / 2 - 10.0, 0))
    return b.add(key.vals())
