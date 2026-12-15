// Para Box (Self-Developed Carrier + Shared Para_Core_RK3572_6L Architecture)
// Outer Envelope: 102.00 x 88.00 x 17.50 mm (157.1 cm^3 — 28.8% thinner than 23.5mm EVT Turnkey Edition!)
// Houses:
//   - Para_Box_Carrier_4L (98.00 x 83.60 x 1.60 mm, 853 tracks 0-DRC) Single-Row All-Rear I/O
//   - Shared Para_Core_RK3572_6L (82.00 x 50.60 x 1.00 mm, 2181 tracks 0-DRC, 16MB ParaBoot NOR)
//   - 15.02 Wh Li-ion Pack in lower zero-glue cradle for 0 ms BQ25798 NVDC UPS backup

$fn = 120;
part = "assembly"; // "assembly", "sleeve", "front_cap", "rear_cap", "endcaps_dxf"

W = 102.00;
H = 17.50;
L = 88.00;
WALL = 1.80;
CAP_T = 2.00;
LIP_T = 0.85;
SLEEVE_L = L - 2 * CAP_T; // 84.00 mm

CAR_BOT_Y = -2.10;
CAR_TOP_Y = CAR_BOT_Y + 1.60; // -0.50 mm

module rounded_rect_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}
module stadium_2d(w, h) {
    dx = (w - h) / 2.0;
    hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
}
module hdmi_2d(tol = 0.16) {
    offset(r = tol) polygon(points = [[-5.4, -2.8], [5.4, -2.8], [7.5, -0.7], [7.5, 2.8], [-7.5, 2.8], [-7.5, -0.7]]);
}

module front_cap_2d() {
    difference() {
        rounded_rect_2d(W, H, 3.0);
        translate([-34.0, 0.0]) circle(d = 6.80);
        translate([ 31.0, 0.0]) circle(d = 1.35);
        translate([ 37.0, 0.0]) circle(d = 1.35);
    }
}

module rear_cap_2d() {
    rj45_cy = CAR_TOP_Y + 4.10;
    hdmi_cy = CAR_TOP_Y + 2.85;
    usba_cy = CAR_TOP_Y + 2.85;
    usbc_cy = CAR_TOP_Y + 1.58;
    difference() {
        rounded_rect_2d(W, H, 3.0);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 48.2, sy * 5.8]) circle(d = 2.1);
        for (rx = [36.50, 19.00]) translate([rx, rj45_cy]) rounded_rect_2d(16.20, 11.40, 0.35);
        translate([2.00, hdmi_cy]) hdmi_2d(0.16);
        for (ux = [-13.80, -28.50]) translate([ux, usba_cy]) rounded_rect_2d(13.60, 6.10, 0.35);
        translate([-41.50, usbc_cy]) stadium_2d(9.24, 3.46);
    }
}

module endcaps_2d() {
    translate([0,  14]) front_cap_2d();
    translate([0, -14]) rear_cap_2d();
}


module wall_keyhole_3d() {
    // 2-axis cruciform M3.5/M4 screw-head entry (d=7.2mm) + 4-way 3.8mm lock slots (blind/outer-wall or bottom-rail safe!)
    union() {
        cylinder(h = 4.2, d = 7.2, center = true);
        hull() { cylinder(h = 4.2, d = 3.8, center = true); translate([0, 0,  4.8]) cylinder(h = 4.2, d = 3.8, center = true); }
        hull() { cylinder(h = 4.2, d = 3.8, center = true); translate([4.8, 0,  0]) cylinder(h = 4.2, d = 3.8, center = true); }
    }
}

module sleeve_3d() {
    difference() {
        linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 3.0);
        linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL, H - 2*WALL, 1.6);
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.26 mm deep)
        translate([31.50,  H/2 - 0.13,  29.50]) cube([15.00, 0.34, 2.00], center = true);
        translate([34.365, H/2 - 0.13,  25.10]) cube([ 9.27, 0.34, 2.00], center = true);
        // Dual 60.0 mm-pitch Cruciform Wall-Mount Keyholes on Bottom (-Y) Face
        for (kx = [-30.0, 30.0]) translate([kx, -H/2, 0.0]) rotate([90, 0, 0]) wall_keyhole_3d();
    }
}

module front_cap_3d() {
    union() {
        linear_extrude(height = CAP_T) front_cap_2d();
        translate([0, 0, CAP_T])
            difference() {
                linear_extrude(height = LIP_T) rounded_rect_2d(W - 2*WALL - 0.25, H - 2*WALL - 0.25, 1.45);
                translate([0, 0, -0.2]) linear_extrude(height = LIP_T + 0.5) rounded_rect_2d(W - 2*WALL - 3.0, H - 2*WALL - 3.0, 1.0);
            }
    }
}

module rear_cap_3d() {
    union() {
        translate([0, 0, -LIP_T])
            difference() {
                linear_extrude(height = LIP_T) rounded_rect_2d(W - 2*WALL - 0.25, H - 2*WALL - 0.25, 1.45);
                translate([0, 0, -0.2]) linear_extrude(height = LIP_T + 0.5) rounded_rect_2d(W - 2*WALL - 3.0, H - 2*WALL - 3.0, 1.0);
            }
        linear_extrude(height = CAP_T) rear_cap_2d();
    }
}

if (part == "endcaps_dxf") endcaps_2d();
else if (part == "sleeve") sleeve_3d();
else if (part == "front_cap") front_cap_3d();
else if (part == "rear_cap") rear_cap_3d();
else {
    color("#23262A") sleeve_3d();
    color("#20242B") translate([0, 0, -SLEEVE_L/2 - CAP_T]) front_cap_3d();
    color("#20242B") translate([0, 0,  SLEEVE_L/2]) rear_cap_3d();
}
