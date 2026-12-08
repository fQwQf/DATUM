// DATUM P15 v44 Final — Cixin P1 (CD8180, 28W TDP) Quiet Active Cooling (348 x 238 x 16.8 mm)
// 94 Wh maximized battery (294 x 88 x 6.2 mm) + 320 mm extended engineering keyboard + LPCAMM2 + Dual M.2 2280
include <../../shared/cad/DATUM_v44_common.scad>
W = 348.0; D = 238.0; H_BASE = 12.0; H_LID = 4.8;
LID_OPEN_ANGLE = 105; SHOW_INTERNALS = true; $fn = 36;

color([0.18, 0.20, 0.22]) difference(){
    datum_v44_micro_wedge_base(W, D, H_BASE, H_BASE - 0.8, 4.2, 3.4, 3.5);
    translate([1.8, 1.8, 1.0]) rounded_rect(W-3.6, D-3.6, H_BASE-2.8, 2.4);
    translate([28.0, D - 8.5, H_BASE - 3.6]) rounded_rect(W - 56.0, 9.0, 4.0, 1.2);
    translate([14.0, 106.0, H_BASE - 2.0]) rounded_rect(320.0, 106.0, 2.6, 1.5);
    translate([95.0, 14.0,  H_BASE - 1.4]) rounded_rect(130.0, 82.0,  1.8, 1.5);
}

translate([0, D - 2.0, H_BASE + 1.05]) rotate([-LID_OPEN_ANGLE, 0, 0]) translate([0, -(D - 2.0), 0])
    color([0.18, 0.20, 0.22]) datum_v44_lid(W, D, H_LID, 1.40, 28.0, 3.5);

if (SHOW_INTERNALS) {
    color([0.12, 0.15, 0.20]) translate([27, 10, 1.4]) rounded_rect(294, 88, 6.2, 2.5);
    color([0.08, 0.27, 0.18]) translate([37, 108, 3.0]) rounded_rect(274, 114, 1.2, 2.0);
    color([0.18, 0.20, 0.22]) for (fx = [64, 284]) translate([fx, 194, 1.6]) cylinder(d=48, h=5.8);
    color([0.72, 0.45, 0.20]) translate([82, 180, 6.0]) rounded_rect(184, 20, 1.6, 2.5);
    color([0.28, 0.30, 0.34]) for (sx = [4, 325]) translate([sx, 16, 1.6]) rounded_rect(19, 76, 5.8, 2.0);
}
