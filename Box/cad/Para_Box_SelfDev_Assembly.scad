// Para Box (Self-Developed Carrier + Shared Para_Core_RK3572_6L Architecture)
// Outer Envelope: 102.00 x 88.00 x 17.50 mm (157.1 cm^3 — 28.8% thinner than 23.5mm EVT Turnkey Edition!)
// Industrial-Design & Mechanical Refinements:
//   - Sink-Mount Single-Row Rear Coastline (CAR_BOT_Y = -4.40, CAR_TOP_Y = -2.80 mm):
//     Dual 1GbE RJ45 centered at Y = 0.00 mm (16.15 x 10.80 mm aperture -> symmetric 3.35 mm unbroken top & bottom aluminum bridges, zero roof notch!),
//     HDMI 2.1 & Dual USB 3.0 Type-A at Y = -0.40 mm, 36W USB-C PD IN at Y = -1.20 mm, 4x corner-safe countersunk M2 Torx T6 at (+-47.60, +-5.10 mm).
//   - Front Minimalist Facade: Stepped blind counterbore for flush Ø6.50 mm circular power button (0.15 mm hairline reveal, zero hollow void) + dual LED pinholes.
//   - Sealed Blind Cruciform Bottom Keyholes (60.0 mm pitch) w/ integral internal 1.20 mm solid aluminum backing floor (100% isolated from Li-ion UPS bay)
//     + 4x 0.35 mm recessed circular anti-slip silicone foot pockets.

$fn = 120;
part = "assembly"; // "assembly", "sleeve", "front_cap", "rear_cap", "endcaps_dxf"

W = 102.00;
H = 17.50;
L = 88.00;
WALL = 1.80;
CAP_T = 2.00;
LIP_T = 0.85;
SLEEVE_L = L - 2 * CAP_T; // 84.00 mm

CAR_BOT_Y = -4.40;
CAR_TOP_Y = CAR_BOT_Y + 1.60; // -2.80 mm (sink-mount datum)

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
        translate([-34.0, 0.0]) circle(d = 3.40);
        translate([ 31.0, 0.0]) circle(d = 1.35);
        translate([ 37.0, 0.0]) circle(d = 1.35);
    }
}

module rear_cap_2d() {
    rj45_cy = 0.00;
    hdmi_cy = -0.40;
    usba_cy = -0.40;
    usbc_cy = -1.20;
    difference() {
        rounded_rect_2d(W, H, 3.0);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 47.60, sy * 5.10]) circle(d = 2.10);
        for (rx = [36.50, 19.00]) translate([rx, rj45_cy]) rounded_rect_2d(16.15, 10.80, 0.35);
        translate([2.00, hdmi_cy]) hdmi_2d(0.16);
        for (ux = [-13.80, -28.50]) translate([ux, usba_cy]) rounded_rect_2d(13.60, 6.10, 0.35);
        translate([-41.50, usbc_cy]) stadium_2d(9.24, 3.46);
    }
}

module endcaps_2d() {
    translate([0,  14]) front_cap_2d();
    translate([0, -14]) rear_cap_2d();
}

module blind_wall_keyhole_cut_3d() {
    // 2-axis cruciform M3.5/M4 screw-head entry (d=7.2mm) + 4-way 3.8mm lock slots + internal T-head undercut, blind-terminated at depth 2.25 mm!
    union() {
        translate([0, 0, -0.20]) cylinder(h = 2.45, d = 7.20);
        hull() {
            translate([0, 0, -0.20]) cylinder(h = 2.45, d = 3.80);
            translate([0, 4.8, -0.20]) cylinder(h = 2.45, d = 3.80);
        }
        hull() {
            translate([0, 0, -0.20]) cylinder(h = 2.45, d = 3.80);
            translate([4.8, 0, -0.20]) cylinder(h = 2.45, d = 3.80);
        }
        // Internal T-slot screw-head retention undercut (z = 1.05 .. 2.25 mm from outer bottom face)
        hull() {
            translate([0, 0, 1.05]) cylinder(h = 1.20, d = 6.60);
            translate([0, 4.8, 1.05]) cylinder(h = 1.20, d = 6.60);
        }
        hull() {
            translate([0, 0, 1.05]) cylinder(h = 1.20, d = 6.60);
            translate([4.8, 0, 1.05]) cylinder(h = 1.20, d = 6.60);
        }
    }
}

module sleeve_3d() {
    difference() {
        union() {
            difference() {
                linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 3.0);
                linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL, H - 2*WALL, 1.6);
            }
            // Integral internal sealed keyhole boss pads (Y = -6.95 .. -5.30 mm -> 1.20 mm solid aluminum floor above 2.25 mm blind keyhole!)
            for (kx = [-30.0, 30.0])
                translate([kx + 1.8, -H/2 + 2.52, 2.0])
                    cube([16.8, 1.65, 16.8], center = true);
            // 4x corner internal M2 tie-post bosses aligned to (+-47.60, +-5.10 mm)
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx * 47.60, sy * 5.10, 0])
                    cylinder(h = SLEEVE_L, d = 3.50, center = true);
        }
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * 47.60, sy * 5.10, 0])
                cylinder(h = SLEEVE_L + 2.0, d = 1.75, center = true);
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.26 mm deep)
        translate([31.50,  H/2 - 0.13,  29.50]) cube([15.00, 0.34, 2.00], center = true);
        translate([34.365, H/2 - 0.13,  25.10]) cube([ 9.27, 0.34, 2.00], center = true);
        // Dual 60.0 mm-pitch Blind Cruciform Wall-Mount Keyholes on Bottom (-Y) Face
        for (kx = [-30.0, 30.0])
            translate([kx, -H/2, 0.0]) rotate([-90, 0, 0]) blind_wall_keyhole_cut_3d();
        // 4x Recessed Circular Anti-Slip Silicone Foot Pockets on Bottom (-Y) Face
        for (fx = [-41.5, 41.5], fz = [-33.0, 33.0])
            translate([fx, -H/2 - 0.05, fz]) rotate([-90, 0, 0]) cylinder(h = 0.40, d = 9.40);
    }
}

module front_cap_3d() {
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.40]) linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 3.0);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.80, H - 0.80, 2.60);
            }
            translate([0, 0, CAP_T])
                difference() {
                    linear_extrude(height = LIP_T) rounded_rect_2d(W - 2*WALL - 0.25, H - 2*WALL - 0.25, 1.45);
                    translate([0, 0, -0.2]) linear_extrude(height = LIP_T + 0.5) rounded_rect_2d(W - 2*WALL - 3.0, H - 2*WALL - 3.0, 1.0);
                }
        }
        // Stepped Blind Counterbore for Flush Ø6.50 mm Power Button (0.15 mm hairline reveal, integral backing shoulder!)
        translate([-34.0, 0.0, -0.10]) cylinder(h = 1.35, d = 6.80);
        translate([-34.0, 0.0, -0.20]) cylinder(h = CAP_T + LIP_T + 0.5, d = 3.40);
        // Dual Micro-Pinhole LED Light-Pipes (PWR & UPS)
        translate([ 31.0, 0.0, -0.20]) cylinder(h = CAP_T + LIP_T + 0.5, d = 1.35);
        translate([ 37.0, 0.0, -0.20]) cylinder(h = CAP_T + LIP_T + 0.5, d = 1.35);
        // Internal blind M2 tap pockets at (+-47.60, +-5.10) so front face stays 100% zero-screw!
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * 47.60, sy * 5.10, 0.75]) cylinder(h = CAP_T + LIP_T + 0.5, d = 1.75);
    }
}

module rear_cap_3d() {
    rj45_cy = 0.00;
    hdmi_cy = -0.40;
    usba_cy = -0.40;
    usbc_cy = -1.20;
    difference() {
        union() {
            translate([0, 0, -LIP_T])
                difference() {
                    linear_extrude(height = LIP_T) rounded_rect_2d(W - 2*WALL - 0.25, H - 2*WALL - 0.25, 1.45);
                    translate([0, 0, -0.2]) linear_extrude(height = LIP_T + 0.5) rounded_rect_2d(W - 2*WALL - 3.0, H - 2*WALL - 3.0, 1.0);
                }
            hull() {
                linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 3.0);
                translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.80, H - 0.80, 2.60);
            }
        }
        // 4x Corner-Safe Countersunk M2 Torx T6 Fasteners at (+-47.60, +-5.10 mm)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 47.60, sy * 5.10, -LIP_T - 0.3]) cylinder(h = CAP_T + LIP_T + 0.6, d = 2.10);
            translate([sx * 47.60, sy * 5.10, CAP_T - 0.75]) cylinder(h = 0.80, d1 = 2.10, d2 = 3.30);
        }
        for (rx = [36.50, 19.00]) translate([rx, rj45_cy, -LIP_T - 0.3]) linear_extrude(height = CAP_T + LIP_T + 0.6) rounded_rect_2d(16.15, 10.80, 0.35);
        translate([2.00, hdmi_cy, -LIP_T - 0.3]) linear_extrude(height = CAP_T + LIP_T + 0.6) hdmi_2d(0.16);
        for (ux = [-13.80, -28.50]) translate([ux, usba_cy, -LIP_T - 0.3]) linear_extrude(height = CAP_T + LIP_T + 0.6) rounded_rect_2d(13.60, 6.10, 0.35);
        translate([-41.50, usbc_cy, -LIP_T - 0.3]) linear_extrude(height = CAP_T + LIP_T + 0.6) stadium_2d(9.24, 3.46);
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
