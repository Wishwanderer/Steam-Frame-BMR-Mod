# Print guide (Prusa Core One L, ASA)

## Order

1. **Coupons** (about 20 minutes in total). Check each one, then edit `cad/params.py`
   and rebuild before printing anything bigger.

   | Coupon | What to check | Parameter to adjust |
   | --- | --- | --- |
   | `coupon_socket` | The Index strap end seats on the disc, the two keys engage, and the centre hole lines up with the strap screw | `SOCK_*`, `POGO_*` |
   | `coupon_band_clamp` | Slip it over the Frame band edge. It should grip firmly without folding the band | `BAND_HEIGHT`, `BAND_THICK`, `BAND_SQUEEZE` |
   | `coupon_xt30` | Left pocket: the male XT30 presses in snugly (cartridge). Right pocket: the female slides in with light friction (dock) | `XT30_W`, `XT30_H`, `TIGHT`, `CLEARANCE` |
   | `coupon_cart_rail` | Slide a printed cartridge (or its tongue) through it: smooth, no wobble | `TONGUE_W`, `TONGUE_H`, `CLEARANCE` |
   | `coupon_pod_profile` | Hold it against the back of the Frame rear pod. The curve should follow the shell with an even 1 mm gap | `POD_BACK_R`, `POD_BACK_Z` |

   ### Size ladders (no calipers needed)

   If you can't measure the real parts, print these instead of guessing. Each one has
   several labelled variants side by side, smallest on the left. Try every variant
   against the real part, pick the best, and copy the printed number into
   `cad/params.py`. The ranges (`LADDER_*` in `params.py`) are guesses centred on the
   current values: if the best fit is at either end of a ladder, shift the range and
   print it again.

   | Ladder | Variants | What to check | Copy into |
   | --- | --- | --- | --- |
   | `coupon_socket_key_ladder` | key width 7.6 to 8.4 | The keys drop into the Index strap end with no rattle and no forcing | `SOCK_KEY_W` |
   | `coupon_socket_disc_ladder` | disc 15.9 to 17.1 | The largest disc that still seats fully in the strap end | `SOCK_DISC_D` |
   | `coupon_m25_hole_ladder` | back row 2.4 to 3.2, front row 3.2 to 4.0 | Back: the strap screw passes freely. Front: your M2.5 insert melts in straight and doesn't spin | `M25_CLEAR`, `M25_INSERT_D` |
   | `coupon_band_slot_ladder` | slot 1.6 to 2.8 | Push the Frame band edge into each slot. Pick the one that grips firmly without creasing the band | that value is `BAND_THICK - BAND_SQUEEZE` |
   | `feeler_comb` | slots 1.6 to 3.0 in 0.1 steps | The narrowest slot the band enters with light drag is its thickness | `BAND_THICK` |
   | `coupon_rail_ladder` | groove clearance 0.10 to 0.40 | Slide the loose tongue key through each groove. Pick the tightest one that slides smoothly with no wobble | `RAIL_CLEAR` |
   | `coupon_pod_gauges` | radius 90, 96, 102 | Hold each arc, centred, against the back of the rear pod. Rocks on the middle: too big. Touches only at the ends: too small | `POD_BACK_R` (interpolate between gauges) |

   Printed slots often come out about 0.1 mm narrow, so check the feeler comb against
   a coin before trusting it. Nominal thicknesses: US penny 1.52 mm, quarter 1.75 mm,
   nickel 1.95 mm; euro 2 cent 1.67 mm, €2 2.20 mm, €1 2.33 mm. If a coin fits the
   slot one size up from its thickness, add that offset to every comb reading.
   Measure `BAND_HEIGHT` (about 35 mm) with a steel ruler; 0.5 mm is close enough
   because the clamp has clearance there.

2. **Side adapters**: `side_adapter_outer_R`, `side_adapter_outer_L`, 2 × `side_adapter_inner`, 2 × `index_washer`.
3. **Rear**: `rear_saddle`, `epod_lid_L`, `epod_lid_R`.
4. **Cartridge**: `cartridge_shell`, `cartridge_lid`. Print one per spare pack.
5. **Desk dock**: `charging_dock`, foot on the bed.

## Settings

| Setting | Value |
| --- | --- |
| Material | ASA for every part. PLA softens at about 55 °C, which is too close to the cells and your head |
| Nozzle / layer | 0.4 mm, 0.2 mm layers (0.15 mm for coupons and the socket) |
| Walls | 4 perimeters, 5 top and bottom layers |
| Infill | 25 % gyroid; 100 % for `side_adapter_outer` bosses (add a modifier) |
| Chamber | Closed, heated chamber as in PrusaSlicer's ASA profile, to stop warping |
| Supports | None. Every part is exported in its print orientation |
| Brim | 3 mm on `rear_saddle` and `cartridge_shell` |

## Orientation (as exported)

- `side_adapter_outer_*`: band face on the bed, socket facing up.
- `side_adapter_inner`: countersunk side on the bed (that face sits against your head).
- `rear_saddle`: standing upright, floor on the bed, pocket open at the top. The wing tops bridge about 40 mm; ASA handles that, but slow the bridge fan if they sag.
- `epod_lid_*`: standing upright on their bottom edge.
- `cartridge_shell`: standing upright, floor on the bed, open top up.

## Hardware

| Item | Qty |
| --- | --- |
| M3 × 4 mm heat-set inserts | 8 (side adapters) |
| M3 × 8 mm countersunk screws | 8 |
| M2.5 heat-set insert | 2 (washers) |
| M2.5 screw, length to suit the Index strap end | 2 |
| Pogo pins, 1.5 mm barrel (same type as Beyondex) | 4 |
| M2 × 3 mm heat-set inserts | 4 per cartridge |
| M2 × 6 mm screws | 4 per cartridge |
| 20 mm hook-and-loop strap, about 250 mm | 2 |
| XT30 male (cartridge) and female (dock) | 1 pair + 1 male per spare cartridge |
