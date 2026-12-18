# Steam Frame BMR audio strap mod

This mod adds a Valve Index head strap and its off-ear BMR speakers to a Steam Frame,
along with a swappable 18650/21700 battery cartridge. The Frame's electronics are
never opened, and nothing on the Frame is cut: everything clamps or straps onto the
stock fabric bands and the rear pod.

![Assembly preview](docs/assembly_preview.png)

*Rough preview on Valve's strap model. Blue parts are printed, the orange part is the
battery cartridge, and grey is the stock Frame strap. The Index strap is not shown
because no CAD for it is published.*

## How it fits together

| Part | Job |
| --- | --- |
| `side_adapter_outer_R/L` + `side_adapter_inner` (x2) | Slim, soft-cornered clamps (15 mm thick) on the Frame's fabric band just behind the front ring. They carry the Index strap end on a socket re-modelled from Project Beyondex, with two pogo pins for the speaker contacts, held by M2.5 screws |
| `index_washer` (x2) | Backing washer with an M2.5 heat-set insert for the strap-end screw |
| `rear_saddle` | The rear module: one curved shell, concentric with the back of the Frame's rear pod, adding about 29 mm behind it. The cartridge drops into a pocket in the middle, flush with the outer face; two wings either side hold the electronics. Held by two 20 mm hook-and-loop straps around the bands |
| `epod_lid_L/R` | Curved, vented lids for the wings. Left wing: IP5389 PD board. Right wing: USB-C audio splitter, amp, 400 mAh audio cell and bq24074 charger |
| `cartridge_shell` + `cartridge_lid` | Swappable 2S battery cartridge, two 21700s standing upright, with its own BMS and fuse. It drops in from the top on guide tongues, the XT30 in its floor plugs onto the module's female, and two sprung detents click it home |
| `charging_dock` | Desk dock: the same curved pocket and XT30 as the module, on a flat foot, plus a box for a second PD board, so a spare cartridge charges from any USB-C PD charger |
| `coupon_*` | Small test prints, including `coupon_cart_rail` for the cartridge slide fit. Print these first |
| `coupon_*_ladder`, `coupon_pod_gauges`, `feeler_comb` | Size ladders: several labelled sizes side by side, so the `VERIFY` values can be found by trial fit without calipers. See the print guide |

The electrical stack, weight budget and battery safety rules are in the project's
hardware stack document. The design notes in [docs/design-notes.md](docs/design-notes.md)
cover where each dimension came from.

## Build the files

```bash
python -m venv .venv && . .venv/bin/activate
pip install cadquery
python cad/build.py            # writes exports/step, exports/stl, exports/3mf
python cad/build.py coupons    # only the test coupons
```

Every dimension is in [cad/params.py](cad/params.py). Values marked `VERIFY` come
from CAD or from Beyondex's model, not from measured parts.

## Printing

See [docs/print-guide.md](docs/print-guide.md). In short: use ASA, print the coupons
first, adjust `params.py`, then print the full parts.

## Licence and credits

Released under **CC BY-NC-SA 4.0**. Non-commercial use only, and remixes must use
the same licence. See [LICENSE](LICENSE).

- Steam Frame geometry is derived from Valve's Steam Frame hardware reference
  (head strap STEP, 2026), © Valve Corporation, CC BY-NC-SA 4.0. See
  [reference/valve/LICENSE-valve.txt](reference/valve/LICENSE-valve.txt). This
  project is not associated with or endorsed by Valve.
- The Index strap socket geometry is re-modelled from
  [Project Beyondex](https://github.com/FluidXR/project-beyondex), © 2025 Fluid
  Immersive, Inc., CC BY-NC-SA 4.0. Their connector incorporates portions of
  Bigscreen's Beyond strap connector (CC BY). See
  [reference/beyondex/LICENSE-beyondex](reference/beyondex/LICENSE-beyondex).

## Model viewer

`viewer/` is a browser viewer for every model: the assembly on Valve's official Steam
Frame CAD, each printed part on its own, and Valve's official Index front-unit CAD.
Valve hasn't published CAD for the Index head strap, so the strap and speakers in the
viewer are an approximate stand-in (`viewer/strap_proxy.py`). `viewer/index.html` is self-contained (three.js r147 and all meshes inline), so it
opens straight from disk with no internet. Rebuild the meshes with
`viewer/viewer_build.py`, then pack them with `viewer/embed.py`.
