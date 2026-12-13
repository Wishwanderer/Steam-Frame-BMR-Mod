# Design notes

## Locked decisions (13 Dec 2026)

- **Full Valve Index head strap**, mounted Project Beyondex-style through two side
  adapters, with pogo pins on the strap's own speaker contacts.
- **Swappable rear battery cartridge**, starting at 2S1P 21700 and scaling up if the
  weight allows.
- **Weight limit: 1 kg total** for the complete headset (read as total, not added weight).
- Steam Frame electronics are never opened. In this version nothing on the Frame is
  cut either.

## Where the geometry comes from

| Feature | Source | Value |
| --- | --- | --- |
| Frame fabric band | Valve head strap STEP, section at Z = −83 mm | 35.1 mm tall, about 2.2 mm thick |
| Front-to-rear cable | Valve STEP | about 4.5–5 mm diameter, about 295 mm long, about 90 mm slack |
| Rear pod back shell | Valve STEP, sampled at Y = 0/20/40/55 mm | Cylinder R ≈ 96.3 mm about the vertical axis, deepest at Z ≈ −187 mm. The shell is shallower toward the top (Y = 55: −180 mm), which leaves a wider gap there |
| Index strap socket | Project Beyondex connector STL, sliced | Disc Ø16.5 × 3.6 mm with a flat at 7.33 mm; two 8 × 3.7 × 2.4 mm keys at ±4.95 mm; M2.5 centre screw; pogo pins 4.96 mm apart, 4.77 mm from centre |
| XT30 cut-outs | Nominal connector size | 10.4 × 5.4 mm. Check with the coupon |

Coordinates match Valve's CAD: origin at the front ring, +X to the wearer's right,
+Y up, −Z toward the back of the head.

## Things to verify on real parts

1. The Index strap end against `coupon_socket`. Beyondex's keys are slightly curved
   where ours are straight slots, so they may need trimming.
2. Where the side adapter sits on the band. `SOCKET_OFFSET_ALONG` and
   `SOCKET_OFFSET_UP` move the Index pivot so the speakers land over your ears.
3. The rear pod's USB-C position. The saddle leaves both ends of the pod open, and
   the electronics pod has cable exits on both sides.
4. Whether the flipped Index strap (cradle on the crown, as in Beyondex) or the normal
   orientation is more comfortable. The side adapters work for both, rotated with
   `SOCKET_ROTATION`.

## Weight estimate (2S1P)

| Item | g |
| --- | --- |
| Steam Frame, complete with stock strap | 430 |
| Index head strap with speakers (est.) | 170 |
| Side adapters, inner plates, washers (printed) | 14 |
| Rear module + 2 wing lids (printed) | 56 |
| Cartridge shell + lid (printed) | 16 |
| Electronics, wiring, BMS, XT30 | 69 |
| Audio cell (400 mAh 1S) + bq24074 charger | 15 |
| 2 × Molicel P45B | 136 |
| Hook-and-loop straps, screws, inserts | 12 |
| **Total** | **918** |

Printed-part weights are CadQuery volume × 1.07 g/cm³ × 0.55 fill. Cartridge
options under the 1 kg limit: 2S1P 21700 (32 Wh, about 918 g) or 2S2P 18650 (about
50 Wh, about 985 g). 2S2P 21700 (65 Wh) comes to about 1,065 g, which only fits if
the Index strap weighs in light. The v2 cartridge holds two upright cells; a 2S2P
version needs a second row of cells and a deeper module, which isn't modelled yet.

## Audio cell

The amp runs from its own 400 mAh 1S LiPo through an Adafruit bq24074 load-sharing
charger. The charger takes 5 V from the IP5389 USB-A output whenever a cartridge is
docked, so audio keeps playing during a cartridge swap and the cell tops up on its
own. Cartridges charge off the head in `charging_dock`, which holds a second
IP5389 board fed from any USB-C PD charger.

## v2: slim rear module and side adapters

- Every face of the rear module is concentric with the pod's back shell (a vertical
  cylinder, R 96.3 mm, fitted from Valve's STEP), so it reads as part of the pod and adds
  about 29 mm behind it (v1 was a 41 mm box with the electronics stacked on top).
- The cells stand upright, so the cartridge's curved faces need almost no extra depth.
  It drops in from the top, which works with a curved pocket because it slides along the
  cylinder's axis.
- The electronics moved from a box on top into two wings beside the cartridge, about
  40 × 99 × 24 mm inside each.
- Where the pod's sides leave the fitted cylinder, the module is relieved by the pod's own
  shape plus 1.2 mm (from Valve's STEP). Fit check: no overlap with the pod, cartridge or lids.
- The side adapters are 15 mm thick (v1 19 mm), with soft 9 mm corners, a tapered boss,
  and M2.5 screws in place of M3.
- About 5 g heavier than v1 in printed parts.
