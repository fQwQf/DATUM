// DATUM A14 v44 Final — Fanless RK3588 Micro-Wedge (308 x 218 mm | Rear 11.8 mm -> Front 10.4 mm, 3.9 mm visual lip)
// Zero fan, zero bottom intake vents, 72 Wh standard rectangular latch battery (254 x 96 x 4.65 mm)
include <../../shared/cad/DATUM_v44_common.scad>
W = 308.0; D = 218.0; H_REAR = 8.2; H_FRONT = 6.8; H_LID = 3.6;
LID_OPEN_ANGLE = 105; SHOW_INTERNALS = true; $fn = 36;

color([0.18, 0.20, 0.22]) difference(){
    datum_v44_micro_wedge_base(W, D, H_REAR, H_FRONT, 3.0, 2.8, 3.2);
    translate([1.6, 1.6, 0.75]) rounded_rect(W-3.2, D-3.2, H_FRONT-1.8, 2.2);
    translate([28.0, D - 8.5, H_REAR - 3.6]) rounded_rect(W - 56.0, 9.0, 4.0, 1.2);
    translate([8.0, 88.5, H_REAR - 2.0]) rounded_rect(292.0, 106.0, 2.5, 1.5);
    translate([89.0, 4.2, H_FRONT - 1.0]) rounded_rect(130.0, 82.0, 1.6, 1.5);
}

translate([0, D - 2.0, H_REAR + 1.05]) rotate([-LID_OPEN_ANGLE, 0, 0]) translate([0, -(D - 2.0), 0])
    color([0.18, 0.20, 0.22]) datum_v44_lid(W, D, H_LID, 1.25, 24.0, 3.2);

if (SHOW_INTERNALS) {
    // 72 Wh Standard Rectangular Latch Battery (254 x 96 x 4.65 mm) — Fan removed!
    color([0.12, 0.15, 0.20]) translate([27, 10, 0.95]) rounded_rect(254, 96, 4.65, 2.0);
    // 248 x 82 x 0.8 mm Fanless RK3588 Mainboard + Full-Width 1.0 mm Vapor Spreader
    color([0.08, 0.27, 0.18]) translate([30, 120, 1.95]) rounded_rect(248, 82, 0.80, 1.5);
    color([0.72, 0.45, 0.20]) translate([42, 146, 4.40]) rounded_rect(224, 34, 1.00, 2.0);
    // Front Undercut Stereo Speaker Chambers
    color([0.28, 0.30, 0.34]) for (sx = [4, 284]) translate([sx, 16, 1.1]) rounded_rect(19, 76, 4.4, 2.0);
}
