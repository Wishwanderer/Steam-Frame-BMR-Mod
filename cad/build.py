"""Regenerate every printable file.

    pip install cadquery
    python cad/build.py            # all parts
    python cad/build.py coupons    # only the test coupons

Writes exports/step, exports/stl and exports/3mf, and prints a size and weight table.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq  # noqa: E402
import parts  # noqa: E402

ASA_DENSITY = 1.07      # g/cm3
SOLID_FRACTION = 0.55   # rough effective fill for 3 walls + 25 % gyroid

COUPONS = {
    "coupon_socket": parts.coupon_socket,
    "coupon_band_clamp": parts.coupon_band_clamp,
    "coupon_xt30": parts.coupon_xt30,
    "coupon_pod_profile": parts.coupon_pod_profile,
    "coupon_cart_rail": parts.coupon_cart_rail,
    "coupon_socket_key_ladder": parts.coupon_socket_key_ladder,
    "coupon_socket_disc_ladder": parts.coupon_socket_disc_ladder,
    "coupon_m25_hole_ladder": parts.coupon_m25_hole_ladder,
    "coupon_band_slot_ladder": parts.coupon_band_slot_ladder,
    "coupon_rail_ladder": parts.coupon_rail_ladder,
    "coupon_pod_gauges": parts.coupon_pod_gauges,
    "feeler_comb": parts.feeler_comb,
}
PARTS = {
    "side_adapter_outer_R": lambda: parts.side_adapter_outer("R"),
    "side_adapter_outer_L": lambda: parts.side_adapter_outer("L"),
    "side_adapter_inner": parts.side_adapter_inner,
    "index_washer": parts.index_washer,
    "cartridge_shell": parts.cartridge_shell,
    "cartridge_lid": parts.cartridge_lid,
    "rear_saddle": parts.rear_saddle,
    "epod_lid_R": lambda: parts.epod_lid("R"),
    "epod_lid_L": lambda: parts.epod_lid("L"),
    "charging_dock": parts.charging_dock,
}


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    todo = dict(COUPONS)
    if only != "coupons":
        todo.update(PARTS)
    root = os.path.join(os.path.dirname(__file__), "..", "exports")
    for sub in ("step", "stl", "3mf"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    print(f"{'part':26s} {'size X x Y x Z (mm)':>26s} {'est. g':>7s}")
    for name, fn in todo.items():
        wp = fn()
        shape = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
        bb = shape.BoundingBox()
        grams = shape.Volume() / 1000 * ASA_DENSITY * SOLID_FRACTION
        print(f"{name:26s} {bb.xlen:8.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} {grams:7.1f}")
        cq.exporters.export(shape, os.path.join(root, "step", name + ".step"))
        cq.exporters.export(shape, os.path.join(root, "stl", name + ".stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(shape, os.path.join(root, "3mf", name + ".3mf"), tolerance=0.02, angularTolerance=0.1)


if __name__ == "__main__":
    main()
