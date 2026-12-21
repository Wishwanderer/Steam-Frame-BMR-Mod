"""Every dimension that drives the printed parts, in millimetres.

Change values here, then run `python cad/build.py` to regenerate STEP, STL and 3MF.
Values marked VERIFY come from CAD or from Project Beyondex's connector, not from
a measured part. Print the test coupons and adjust before printing full parts.
"""

# --- Printer / material ----------------------------------------------------
CLEARANCE = 0.25          # general sliding fit for ASA on a Prusa Core One L
TIGHT = 0.12              # press fit

# --- Hardware ----------------------------------------------------------------
M3_CLEAR = 3.4
M3_CSK_D = 6.4            # countersink head diameter
M3_INSERT_D = 4.0         # hole for M3 x 4 mm heat-set insert (check your insert)
M3_INSERT_DEPTH = 4.6
M25_CLEAR = 2.8
M25_INSERT_D = 3.6        # M2.5 heat-set insert hole
M2_INSERT_D = 3.2
M2_CLEAR = 2.3

# --- Steam Frame fabric band (measured from Valve's strap STEP) -------------
BAND_HEIGHT = 35.1        # VERIFY with calipers
BAND_THICK = 2.2          # VERIFY
BAND_SQUEEZE = 0.4        # how much the clamp compresses the band

# --- Index strap end socket (re-modelled from Project Beyondex connector) ----
# Origin = centre of the Index strap pivot. VERIFY all on the real strap.
SOCK_DISC_D = 16.5
SOCK_DISC_H = 3.6
SOCK_FLAT = 7.33          # flat cut this far from centre (Beyondex)
SOCK_KEY_W = 8.0          # two keys that sit in the Index strap end
SOCK_KEY_H = 3.7
SOCK_KEY_TALL = 2.4
SOCK_KEY_OFFSET = 4.95    # key centres at +/- this in Y
SOCK_SCREW_D = M25_CLEAR  # centre screw, M2.5
SOCK_SCREW_CB_D = 4.6
SOCK_SCREW_CB_DEPTH = 2.6
POGO_PITCH = 4.96         # distance between the two speaker pogo pins
POGO_OFFSET = 4.77        # pogo pair centre from the pivot centre (Y)
POGO_D = 1.6              # pogo barrel hole (1.5 mm pins)
POGO_CB_D = 2.6           # pogo flange / solder cup counterbore

# --- Side adapter (v2: slim) ------------------------------------------------
CLAMP_LEN = 36.0          # along the band
CLAMP_RAIL = 6.5          # rail width above and below the band (M2.5 screw land)
CLAMP_OUTER_T = 3.2
CLAMP_INNER_T = 2.0
CLAMP_CORNER_R = 9.0      # soft, pebble-like outline to match the Frame's front ring
M25_CSK_D = 5.0
SOCKET_STANDOFF = 4.0     # boss height between clamp face and socket disc (wire channel inside)
SOCKET_OFFSET_ALONG = 0.0 # move the socket along the band (+ = toward rear)
SOCKET_OFFSET_UP = 8.0    # move the socket up from band centre
SOCKET_ROTATION = 0.0     # degrees about the socket axis

# --- Rear module (v2): one curved shell that wraps the back of the Frame rear pod.
# The pod's back shell is a vertical cylinder (radius POD_BACK_R, deepest at Z = POD_BACK_Z).
# Every face of the module is concentric with it, so it reads as part of the pod.
SADDLE_GAP = 1.0          # air gap to the pod back shell
MOD_INNER_WALL = 2.0      # wall between the pod and the cartridge/wings
MOD_Y0 = -29.0            # bottom of the module, Valve CAD Y (pod spans about -20 to 66)
MOD_FLOOR_H = 13.0        # floor block under the cartridge: female XT30 + wiring
MOD_DIVIDER = 3.6         # wall between the cartridge pocket and each wing
MOD_END_WALL = 2.0
WING_IN_W = 40.0          # wing interior width (arc length). Left wing: PD board on end.
                          # Right wing: USB-C audio splitter, amp, audio cell, bq24074.
WING_LID_T = 1.8
STRAP_SLOT_W = 21.0       # for 20 mm hook-and-loop straps around the bands
STRAP_SLOT_T = 3.0
EAR_LEN = 8.0             # strap ear beyond each wing
POD_BACK_R = 96.3         # Frame rear pod back shell, fitted from Valve CAD (VERIFY)
POD_BACK_Z = -187.0       # its deepest point, Valve CAD Z
SADDLE_W = 80.0           # width of the pod-profile test coupon
SADDLE_T = 3.0

# --- Battery cartridge (v2): two cells standing upright, slides down into the module
CELL_D = 21.7             # 21700; use 18.6 for 18650
CELL_L = 70.2             # 21700; use 65.2 for 18650
CELL_GAP = 1.0            # fish-paper + shrink between cells
BMS_BAY = 14.0            # under the cells: BMS, fuse, back of the XT30
STRIP_BAY = 3.0           # above the cells: nickel strip
CART_WALL = 1.6
CART_FLOOR = 2.0
CART_LID_T = 2.4
TONGUE_W = 3.0            # guide tongues on both sides of the cartridge, run in grooves
TONGUE_H = 2.0
RAIL_CLEAR = CLEARANCE   # gap around the guide tongues in their grooves (tune with the rail ladder)
XT30_W = 10.4             # XT30 housing cut-out, VERIFY with your connectors
XT30_H = 5.4
XT30_LEN = 16.0
XT30_PROUD = 5.0          # how far the dock's female XT30 stands above the floor

# --- Desk charging dock (cartridge + second PD board, charged from any USB-C PD charger)
CDOCK_BOARD_X = 66.0      # pocket for the PD board, VERIFY against the board you buy
CDOCK_BOARD_Y = 36.0
CDOCK_BOARD_Z = 16.0

# --- Size ladders (test prints for the VERIFY values, no calipers needed) ----
# Each ladder prints several labelled variants side by side. Try each against the real
# part, pick the one that fits best, and copy its value into the parameter above.
# The ranges are guesses centred on the current values: if the best fit is at either
# end, shift the range and print again.
LADDER_SOCK_KEY_W = [7.6, 7.8, 8.0, 8.2, 8.4]        # -> SOCK_KEY_W
LADDER_SOCK_DISC_D = [15.9, 16.2, 16.5, 16.8, 17.1]  # -> SOCK_DISC_D
LADDER_M25_CLEAR = [2.4, 2.6, 2.8, 3.0, 3.2]         # -> M25_CLEAR (strap screw passes freely)
LADDER_M25_INSERT = [3.2, 3.4, 3.6, 3.8, 4.0]        # -> M25_INSERT_D (insert melts in, doesn't spin)
LADDER_BAND_SLOT = [1.6, 1.9, 2.2, 2.5, 2.8]         # band slot gap: see print guide
LADDER_RAIL_CLEAR = [0.10, 0.18, 0.25, 0.32, 0.40]   # -> RAIL_CLEAR
LADDER_POD_R = [90.0, 96.0, 102.0]                   # -> POD_BACK_R
POD_GAUGE_ARC = 80.0      # chord-ish arc length of each pod gauge
FEELER_MIN = 1.6          # feeler comb: first slot
FEELER_MAX = 3.0          # last slot
FEELER_STEP = 0.1
