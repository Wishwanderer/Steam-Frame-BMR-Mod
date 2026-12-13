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
