"""Printed parts for the Steam Frame + Valve Index BMR strap mod.

All parts are built with CadQuery from the values in params.py.
Each function returns a cq.Workplane in its print orientation (flat face on Z=0).

Design summary (see docs/design-notes.md):
- side_adapter_outer / side_adapter_inner: clamp onto the Steam Frame's fabric band
  near the front ring (no cutting) and carry the Valve Index strap end on a socket
  re-modelled from Project Beyondex, with two pogo pins for the speaker contacts.
- rear_saddle: sits on the back of the Frame's rear pod, held by hook-and-loop straps
  around the bands; carries the cartridge dock and the electronics pod.
- cartridge_shell / cartridge_lid: swappable 2S battery cartridge with XT30 at the base.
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
def index_socket():
    """Disc that the Index strap end bolts onto. Origin = pivot centre, base at Z=0."""
    disc = cq.Workplane("XY").circle(P.SOCK_DISC_D / 2).extrude(P.SOCK_DISC_H)
    # flat on the -X side (Beyondex geometry)
    disc = disc.cut(
        cq.Workplane("XY").center(-P.SOCK_FLAT - 10, 0).rect(20, 40).extrude(P.SOCK_DISC_H)
    )
    keys = (
        cq.Workplane("XY")
        .workplane(offset=P.SOCK_DISC_H)
        .pushPoints([(0, P.SOCK_KEY_OFFSET), (0, -P.SOCK_KEY_OFFSET)])
        .slot2D(P.SOCK_KEY_W, P.SOCK_KEY_H)
        .extrude(P.SOCK_KEY_TALL)
    )
    s = disc.union(keys)
    top = P.SOCK_DISC_H + P.SOCK_KEY_TALL
    # centre screw with counterbore from below
    s = s.cut(cq.Workplane("XY").circle(P.SOCK_SCREW_D / 2).extrude(top))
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
# Band clamp + side adapter
# ---------------------------------------------------------------------------
def _clamp_dims():
    band_h = P.BAND_HEIGHT + 2 * P.CLEARANCE
    h = band_h + 2 * P.CLAMP_RAIL
    screw_y = band_h / 2 + P.CLAMP_RAIL / 2
    screw_x = P.CLAMP_LEN / 2 - 6
    screws = [(sx, sy) for sx in (-screw_x, screw_x) for sy in (-screw_y, screw_y)]
    return band_h, h, screws


def side_adapter_outer(side="R"):
    """Outer clamp plate + standoff + Index socket. Printed socket-up.

    Local frame: X = along the band (+X toward the back of the head for side R),
    Y = up, Z = outward from the head. The band sits against Z=0.
    """
    band_h, h, screws = _clamp_dims()
    gap = P.BAND_THICK - P.BAND_SQUEEZE
    plate = _rounded_box(P.CLAMP_LEN, h, P.CLAMP_OUTER_T, 4).translate((0, 0, gap))
    # rails above and below the band act as spacers down to Z=0
    rails = (
        cq.Workplane("XY")
        .pushPoints([(0, band_h / 2 + P.CLAMP_RAIL / 2), (0, -(band_h / 2 + P.CLAMP_RAIL / 2))])
        .rect(P.CLAMP_LEN, P.CLAMP_RAIL)
        .extrude(gap)
    )
    body = plate.union(rails)
    # grip ridges across the band face
    ridges = cq.Workplane("XY").workplane(offset=gap - 0.4)
    for i in range(-3, 4):
        ridges = ridges.union(
            cq.Workplane("XY").workplane(offset=gap - 0.4).center(i * 5, 0).rect(1.0, band_h - 2).extrude(0.4)
        )
    body = body.union(ridges)
    # heat-set inserts from the band side
    body = body.cut(
        cq.Workplane("XY").pushPoints(screws).circle(P.M3_INSERT_D / 2).extrude(P.M3_INSERT_DEPTH)
    )
    # standoff boss and socket
    sx, sy = P.SOCKET_OFFSET_ALONG, P.SOCKET_OFFSET_UP
    z0 = gap + P.CLAMP_OUTER_T
    boss = cq.Workplane("XY").workplane(offset=z0).center(sx, sy).circle(10).extrude(P.SOCKET_STANDOFF)
    body = body.union(boss)
    sock = index_socket().rotate((0, 0, 0), (0, 0, 1), P.SOCKET_ROTATION)
    if side == "L":
        sock = sock.mirror("XZ")
    body = body.union(sock.translate((sx, sy, z0 + P.SOCKET_STANDOFF)))
    # wire channel from the pogo counterbores down through the boss and out the bottom edge
    pogo_y = -P.POGO_OFFSET if side == "R" else P.POGO_OFFSET
    chan = (
        cq.Workplane("XY").workplane(offset=z0 + 1.2).center(sx, sy + pogo_y)
        .rect(P.POGO_PITCH + 3.0, 3.0).extrude(P.SOCKET_STANDOFF + 0.5)
    )
    exit_ = (
        cq.Workplane("XY").workplane(offset=z0 + 1.2)
        .center(sx, (sy + pogo_y - (h / 2 + 2)) / 2 + 0.0)
        .rect(3.0, abs(sy + pogo_y + h / 2 + 2)).extrude(2.6)
    )
    body = body.cut(chan).cut(exit_)
    if side == "L":
        body = body.mirror("YZ")
    return body


def side_adapter_inner():
    """Thin inner plate (head side). Countersunk M3 screws go through it into the outer plate."""
    band_h, h, screws = _clamp_dims()
    plate = _rounded_box(P.CLAMP_LEN, h, P.CLAMP_INNER_T, 4)
    plate = plate.cut(cq.Workplane("XY").pushPoints(screws).circle(P.M3_CLEAR / 2).extrude(P.CLAMP_INNER_T))
    # countersinks on the bed side (Z=0 faces the head)
    for pt in screws:
        cone = cq.Solid.makeCone(P.M3_CSK_D / 2, P.M3_CLEAR / 2, (P.M3_CSK_D - P.M3_CLEAR) / 2,
                                 pnt=cq.Vector(pt[0], pt[1], 0))
        plate = plate.cut(cq.Workplane().add(cone))
    ridges = cq.Workplane("XY")
    for i in range(-3, 4):
        ridges = ridges.union(
            cq.Workplane("XY").workplane(offset=P.CLAMP_INNER_T).center(i * 5 + 2.5, 0)
            .rect(1.0, band_h - 2).extrude(0.4)
        )
    plate = plate.union(ridges)
    return plate.edges("<Z").fillet(0.6)


# ---------------------------------------------------------------------------
# Battery cartridge
# ---------------------------------------------------------------------------
def _cart_inner():
    cx = P.CELL_L + P.BMS_BAY + P.STRIP_BAY
    cy = P.CELL_ROWS_Y * P.CELL_D + (P.CELL_ROWS_Y - 1) * P.CELL_GAP + 2 * P.CLEARANCE
    cz = P.CELL_ROWS_Z * P.CELL_D + (P.CELL_ROWS_Z - 1) * P.CELL_GAP + 2 * P.CLEARANCE
    return cx, cy, cz


def cartridge_dims():
    cx, cy, cz = _cart_inner()
    return cx + 2 * P.CART_WALL, cy + 2 * P.CART_WALL, cz + P.CART_WALL + P.CART_LID_T


def cartridge_shell():
    """Open-top box. X = cell axis (across the head), Y = up when docked, Z = away from head.
    The cartridge slides into the dock along +X. The XT30 (male, on the BMS output) sits
    in the +X face, at the BMS end; the latch window is in the -X face.
    Rail flanges run along the top and bottom (Y) faces. Printed open side up.
    """
    cx, cy, cz = _cart_inner()
    ox, oy, oz = cartridge_dims()
    shell = _rounded_box(ox, oy, oz - P.CART_LID_T, 3)
    shell = shell.cut(
        cq.Workplane("XY").workplane(offset=P.CART_WALL).rect(cx, cy).extrude(oz)
    )
    # rail flanges along the top and bottom faces, on the head side (Z=0)
    fl = cq.Workplane("XY").pushPoints([(0, -(oy / 2 + P.CART_FLANGE / 2 - 0.01)), (0, oy / 2 + P.CART_FLANGE / 2 - 0.01)]) \
        .rect(ox - 6, P.CART_FLANGE).extrude(3.0)
    shell = shell.union(fl)
    # cell cradles (ribs) so cells don't rattle
    zc = P.CART_WALL + P.CLEARANCE + P.CELL_D / 2
    for zrow in range(P.CELL_ROWS_Z):
        for row in range(P.CELL_ROWS_Y):
            if zrow > 0:
                continue
            yc = -cy / 2 + P.CLEARANCE + P.CELL_D / 2 + row * (P.CELL_D + P.CELL_GAP)
            for xr in (-P.CELL_L / 3, P.CELL_L / 3):
                x0 = -cx / 2 + P.STRIP_BAY + P.CELL_L / 2 + xr
                rib = cq.Workplane("YZ").workplane(offset=x0 - 1).center(yc, P.CART_WALL) \
                    .rect(P.CELL_D + 0.8, 6, centered=(True, False)).extrude(2)
                cell = cq.Workplane("YZ").workplane(offset=x0 - 2).center(yc, zc).circle(P.CELL_D / 2 + 0.2).extrude(4)
                shell = shell.union(rib.cut(cell))
    # XT30 pocket in the +X face (BMS end)
    xt = cq.Workplane("YZ").workplane(offset=ox / 2).center(0, P.CART_WALL + 6) \
        .rect(P.XT30_W + P.TIGHT, P.XT30_H + P.TIGHT).extrude(-(P.CART_WALL + 0.1))
    shell = shell.cut(xt)
    # latch window in the -X face
    shell = shell.cut(
        cq.Workplane("YZ").workplane(offset=-ox / 2).center(0, (oz - P.CART_LID_T) / 2)
        .rect(P.LATCH_W + 1, 3.0).extrude(P.CART_WALL + 0.1)
    )
    # lid screws into 4 corner bosses with M2 heat-set inserts
    for sx in (-cx / 2 + 3.5, cx / 2 - 3.5):
        for sy in (-cy / 2 + 3.5, cy / 2 - 3.5):
            boss = cq.Workplane("XY").center(sx, sy).circle(3.4).extrude(oz - P.CART_LID_T)
            shell = shell.union(boss).cut(
                cq.Workplane("XY").workplane(offset=oz - P.CART_LID_T - 5).center(sx, sy)
                .circle(P.M2_INSERT_D / 2).extrude(5)
            )
    return shell


def cartridge_lid():
    cx, cy, _ = _cart_inner()
    ox, oy, _ = cartridge_dims()
    lid = _rounded_box(ox, oy, P.CART_LID_T, 3)
    pts = [(sx, sy) for sx in (-cx / 2 + 3.5, cx / 2 - 3.5) for sy in (-cy / 2 + 3.5, cy / 2 - 3.5)]
    lid = lid.cut(cq.Workplane("XY").pushPoints(pts).circle(P.M2_CLEAR / 2).extrude(P.CART_LID_T))
    # vent slots over the cells
    for i in range(-5, 6):
        lid = lid.cut(cq.Workplane("XY").center(i * 6 - P.BMS_BAY / 2, 0).slot2D(cy * 0.6, 2.0, angle=90).extrude(P.CART_LID_T))
    return lid


# ---------------------------------------------------------------------------
# Rear saddle with dock and electronics pod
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
    """Conformal saddle on the back of the Frame's rear pod (built in Valve CAD
    coordinates, then turned so the dock face is flat on the bed).

    - The head side follows the pod's back shell with a SADDLE_GAP air gap.
    - Four slots take 20 mm hook-and-loop straps that wrap the Frame bands at the pod.
    - The dock takes the cartridge sliding in along +X; the female XT30 sits in the +X
      end wall and a cantilever latch at the -X end catches the cartridge.
    - The electronics pod sits above the dock.
    """
    # The pod's back shell, fitted from Valve's STEP (see docs/design-notes.md):
    # a cylinder about the vertical axis, radius POD_BACK_R, deepest point at Z = POD_BACK_Z.
    zback = P.POD_BACK_Z
    ox, oy, oz = cartridge_dims()
    zf = zback - P.SADDLE_T - P.SADDLE_GAP          # flat dock plane
    rail_t, lip = 3.0, 2.0
    dock_w = ox + 2 * P.CLEARANCE + 2 * 5.0         # end wall + latch room
    dock_h = oy + 2 * P.CART_FLANGE + 2 * P.CLEARANCE + 2 * rail_t
    y_dock0 = P.SADDLE_Y0
    y_mid = y_dock0 + dock_h / 2
    # conformal wedge (only as wide as needed)
    depth = 16.0 + P.SADDLE_T
    blank = cq.Workplane("XY").box(P.SADDLE_W, dock_h, depth, centered=(True, False, False)) \
        .translate((0, y_dock0, zf))
    zc = zback + P.POD_BACK_R
    cyl = cq.Workplane("XZ").center(0, zc).circle(P.POD_BACK_R + P.SADDLE_GAP) \
        .extrude(-(dock_h + 2)).translate((0, y_dock0 - 1, 0))
    sad = blank.cut(cyl)
    # lightening channels through the wedge (also lets air flow behind the head)
    for sgn in (-1, 1):
        for x0, x1, top in ((4, 12, 2.2), (14, 24, 3.1), (26, 36, 5.8)):
            ch = cq.Workplane("XY").box(x1 - x0, dock_h + 2, top, centered=(False, False, False)) \
                .translate((x0 if sgn > 0 else -x1, y_dock0 - 1, zf))
            sad = sad.cut(ch)
    # flat dock back plate (wider than the wedge)
    plate = cq.Workplane("XY").box(dock_w, dock_h, 2.4, centered=(True, False, False)) \
        .translate((0, y_dock0, zf - 2.4 + 0.01))
    sad = sad.union(plate)
    z0 = zf - 2.4                                     # cartridge head side sits here
    # top and bottom rails with lips over the cartridge flanges
    for top_side in (False, True):
        y_r = y_dock0 + dock_h - rail_t if top_side else y_dock0
        rail = cq.Workplane("XY").box(dock_w, rail_t, 3.0 + lip + P.CLEARANCE, centered=(True, False, False)) \
            .translate((0, y_r, z0 - (3.0 + lip + P.CLEARANCE)))
        y_l = y_r - (P.CART_FLANGE + P.CLEARANCE - 0.3) if top_side else y_r + rail_t
        lip_b = cq.Workplane("XY").box(dock_w, P.CART_FLANGE + P.CLEARANCE - 0.3, lip, centered=(True, False, False)) \
            .translate((0, y_l, z0 - (3.0 + lip + P.CLEARANCE)))
        sad = sad.union(rail).union(lip_b)
    # +X end wall with the female XT30
    x_end = ox / 2 + P.CLEARANCE
    wall = cq.Workplane("XY").box(5.0, dock_h, oz + 1.0, centered=(False, False, False)) \
        .translate((x_end, y_dock0, z0 - oz - 1.0))
    wall = wall.cut(
        cq.Workplane("YZ").workplane(offset=x_end).center(y_mid, z0 - P.CART_WALL - 6)
        .rect(P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE).extrude(5.0)
    )
    sad = sad.union(wall)
    # -X latch: cantilever from the back plate with a hook that drops into the cartridge window
    x_l = -ox / 2 - P.CLEARANCE
    arm = cq.Workplane("XY").box(2.0, P.LATCH_W, oz * 0.5 + 6, centered=(False, True, False)) \
        .translate((x_l - 4.5, y_mid, z0 - (oz * 0.5 + 6)))
    hook = cq.Workplane("XY").box(4.2, P.LATCH_W, 2.4, centered=(False, True, False)) \
        .translate((x_l - 2.6, y_mid, z0 - (oz - P.CART_LID_T) / 2 - 1.2))
    tab = cq.Workplane("XY").box(6.0, P.LATCH_W + 4, 2.0, centered=(False, True, False)) \
        .translate((x_l - 8.5, y_mid, z0 - (oz * 0.5 + 6)))
    sad = sad.union(arm).union(hook).union(tab)
    # hook-and-loop strap slots through the plate ends
    for sgn in (-1, 1):
        slot = cq.Workplane("XY").box(P.STRAP_SLOT_T, P.STRAP_SLOT_W, 30, centered=(True, True, True)) \
            .translate((sgn * (P.SADDLE_W / 2 - 4), y_mid, zf))
        sad = sad.cut(slot)
    # electronics pod above the dock
    ew, eh, ed = P.EPOD_IN_X + 2 * P.EPOD_WALL, P.EPOD_IN_Y + 2 * P.EPOD_WALL, P.EPOD_IN_Z + P.EPOD_WALL
    ey0 = y_dock0 + dock_h
    epod = cq.Workplane("XY").box(ew, eh, ed + 2.4, centered=(True, False, False)).translate((0, ey0, z0 - ed))
    epod = epod.cut(
        cq.Workplane("XY").box(P.EPOD_IN_X, P.EPOD_IN_Y, P.EPOD_IN_Z + 1, centered=(True, False, False))
        .translate((0, ey0 + P.EPOD_WALL, z0 - ed - 1))
    )
    # cable exits in both end walls (USB-C to the pod's side port, speaker wires forward)
    for sgn in (-1, 1):
        epod = epod.cut(
            cq.Workplane("XY").box(P.EPOD_WALL + 2, 10, 6, centered=(True, True, False))
            .translate((sgn * (ew / 2 - P.EPOD_WALL / 2), ey0 + eh / 2, z0 - ed + 2))
        )
    # power lead from the dock XT30 into the e-pod
    epod = epod.cut(
        cq.Workplane("XY").box(6, 6, 6, centered=(True, True, False)).translate((ox / 2 - 4, ey0 + 1, z0 - 8))
    )
    sad = sad.union(epod)
    if not print_orient:
        return sad
    # print orientation: dock face down on the bed
    return sad.translate((0, 0, -zf)).rotate((0, 0, 0), (0, 1, 0), 180)


def epod_lid():
    ew, eh = P.EPOD_IN_X + 2 * P.EPOD_WALL, P.EPOD_IN_Y + 2 * P.EPOD_WALL
    lid = cq.Workplane("XY").box(ew, eh, 1.6, centered=(True, True, False))
    lip = cq.Workplane("XY").workplane(offset=1.6).rect(P.EPOD_IN_X - 0.4, P.EPOD_IN_Y - 0.4).rect(P.EPOD_IN_X - 3.6, P.EPOD_IN_Y - 3.6).extrude(2.0)
    lid = lid.union(lip)
    for i in range(-4, 5):
        lid = lid.cut(cq.Workplane("XY").center(i * 7, 0).slot2D(P.EPOD_IN_Y * 0.55, 2.0, angle=90).extrude(1.6))
    return lid


def charging_dock():
    """Desk charging dock: the cartridge slides in exactly as on the headset, and a
    second PD power-bank board behind the end wall charges it from a USB-C charger.
    Printed base-down."""
    ox, oy, oz = cartridge_dims()
    rail_t, lip = 3.0, 2.0
    dock_w = ox + 2 * P.CLEARANCE + 2 * 5.0
    dock_h = oy + 2 * P.CART_FLANGE + 2 * P.CLEARANCE + 2 * rail_t
    base_t = 3.0
    d = cq.Workplane("XY").box(dock_w, dock_h, base_t, centered=(True, True, False))
    for sgn in (-1, 1):
        y_r = sgn * (dock_h / 2 - rail_t / 2)
        d = d.union(cq.Workplane("XY").box(dock_w, rail_t, base_t + 3.0 + lip + P.CLEARANCE, centered=(True, True, False)).translate((0, y_r, 0)))
        lw = P.CART_FLANGE + P.CLEARANCE - 0.3
        y_l = sgn * (dock_h / 2 - rail_t - lw / 2)
        d = d.union(cq.Workplane("XY").box(dock_w, lw, lip, centered=(True, True, False)).translate((0, y_l, base_t + 3.0 + P.CLEARANCE)))
    x_end = ox / 2 + P.CLEARANCE
    wall = cq.Workplane("XY").box(5.0, dock_h, base_t + oz + 1.0, centered=(False, True, False)).translate((x_end, 0, 0))
    wall = wall.cut(
        cq.Workplane("YZ").workplane(offset=x_end).center(0, base_t + P.CART_WALL + 6)
        .rect(P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE).extrude(5.0)
    )
    d = d.union(wall)
    # PD board box behind the end wall, open top, USB-C slot in the far wall
    bx, by, bz = P.CDOCK_BOARD_X + 2 * P.EPOD_WALL, P.CDOCK_BOARD_Y + 2 * P.EPOD_WALL, P.CDOCK_BOARD_Z + base_t
    box = cq.Workplane("XY").box(by, bx, bz, centered=(False, True, False)).translate((x_end + 5.0, 0, 0))
    box = box.cut(cq.Workplane("XY").box(P.CDOCK_BOARD_Y, P.CDOCK_BOARD_X, bz, centered=(False, True, False))
                  .translate((x_end + 5.0 + P.EPOD_WALL, 0, base_t)))
    box = box.cut(cq.Workplane("XY").box(P.EPOD_WALL + 2, 12, 7, centered=(False, True, False))
                  .translate((x_end + 5.0 + by - P.EPOD_WALL - 1, 0, base_t + 2)))
    box = box.cut(cq.Workplane("XY").box(6, 8, 6, centered=(False, True, False)).translate((x_end - 0.5, 0, base_t + P.CART_WALL + 12)))
    return d.union(box)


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
    """10 mm strip of the saddle's pod-facing curve: hold it against the back of the
    Frame's rear pod to check POD_BACK_R before printing the full saddle."""
    zf = P.POD_BACK_Z - P.SADDLE_T - P.SADDLE_GAP
    blank = cq.Workplane("XY").box(P.SADDLE_W, 10, 16.0 + P.SADDLE_T, centered=(True, False, False)).translate((0, 0, zf))
    zc = P.POD_BACK_Z + P.POD_BACK_R
    cyl = cq.Workplane("XZ").center(0, zc).circle(P.POD_BACK_R + P.SADDLE_GAP).extrude(-12).translate((0, -1, 0))
    return blank.cut(cyl).translate((0, 0, -zf)).rotate((0, 0, 0), (1, 0, 0), -90)


def coupon_xt30():
    """XT30 pocket test, both the tight (cartridge) and clearance (dock) cut-outs."""
    b = _rounded_box(34, 14, 6.0, 2)
    b = b.cut(cq.Workplane("XY").center(-8, 0).rect(P.XT30_W + P.TIGHT, P.XT30_H + P.TIGHT).extrude(6.0))
    b = b.cut(cq.Workplane("XY").center(8, 0).rect(P.XT30_W + P.CLEARANCE, P.XT30_H + P.CLEARANCE).extrude(6.0))
    return b
