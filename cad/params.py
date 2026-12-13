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

# --- Side adapter ------------------------------------------------------------
CLAMP_LEN = 40.0          # along the band
CLAMP_RAIL = 9.0          # rail width above and below the band (screw land)
CLAMP_OUTER_T = 5.0
CLAMP_INNER_T = 2.4
SOCKET_STANDOFF = 6.0     # boss height between clamp face and socket disc
SOCKET_OFFSET_ALONG = 0.0 # move the socket along the band (+ = toward rear)
SOCKET_OFFSET_UP = 8.0    # move the socket up from band centre
SOCKET_ROTATION = 0.0     # degrees about the socket axis

# --- Rear module (saddle on the Frame rear pod + cartridge dock + e-pod) ----
SADDLE_W = 80.0           # width of the conformal wedge across the head (X)
SADDLE_Y0 = -8.0          # bottom edge of the dock, Valve CAD Y
POD_BACK_R = 96.3         # Frame rear pod back shell, fitted from Valve CAD (VERIFY)
POD_BACK_Z = -187.0       # its deepest point, Valve CAD Z
SADDLE_T = 3.0            # min wall behind the pod surface
SADDLE_GAP = 1.0         # air gap to the pod back shell
STRAP_SLOT_W = 21.0       # for 20 mm hook-and-loop straps
STRAP_SLOT_T = 3.0

# --- Battery cartridge -------------------------------------------------------
CELL_D = 21.7             # 21700; use 18.6 for 18650
CELL_L = 70.2             # 21700; use 65.2 for 18650
CELL_ROWS_Y = 2           # 2 = 2S1P; with CELL_ROWS_Z = 2 -> 2S2P
CELL_ROWS_Z = 1
CELL_GAP = 1.0            # fish-paper + shrink between cells
BMS_BAY = 14.0            # space at one end for BMS, fuse, nickel strip
STRIP_BAY = 3.0           # space at the other end for nickel strip
CART_WALL = 1.8
CART_LID_T = 1.6
CART_FLANGE = 2.2         # rail flange on each side
XT30_W = 10.4             # XT30 housing cut-out, VERIFY with your connectors
XT30_H = 5.4
XT30_DEPTH = 9.0
LATCH_W = 8.0

# --- Electronics pod (sits above the dock) ----------------------------------
EPOD_IN_X = 92.0          # interior: PD board, StarTech splitter, amp,
EPOD_IN_Y = 32.0          # audio cell (38 x 25 x 6) and bq24074 charger, stacked two deep
EPOD_IN_Z = 18.0
EPOD_WALL = 1.8

# --- Desk charging dock (cartridge + second PD board, charged from any USB-C PD charger)
CDOCK_BOARD_X = 66.0      # pocket for the PD board, VERIFY against the board you buy
CDOCK_BOARD_Y = 36.0
CDOCK_BOARD_Z = 16.0
