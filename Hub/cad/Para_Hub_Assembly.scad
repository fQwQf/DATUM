// Para Hub (Scheme A: Pure Axial Front-Rear Symmetric 10Gbps + 2.5GbE Flagship Desktop Dock)
// Outer Envelope: 68.00 x 42.00 x 13.00 mm (37.1 cm^3 — 1.619 : 1 Golden-Ratio Footprint matching Mark #1!)
//   - Left (-X = -34.00 mm) & Right (+X = +34.00 mm) Extruded 6063-T5 Sidewalls: 100% SOLID, ZERO SIDE CUTOUTS
//     (eliminates secondary CNC side-clamping completely, saving ~9-12 CNY/unit!)
//   - Front Quick-Access Cap (-Z = -21.00 mm): 100% X & Y MIRROR-SYMMETRIC ZERO-SCREW FACE at Y = 0.00 mm dead-center!
//     * Left 10Gbps USB 3.2 Gen2 Type-A (X = -17.00, Y = 0.00 mm)
//     * Center 10Gbps USB 3.2 Gen2 Type-C Data (X = 0.00, Y = 0.00 mm) + Centered Status LED Pinhole (X = 0.00, Y = +3.35 mm)
//     * Right 10Gbps USB 3.2 Gen2 Type-A (X = +17.00, Y = 0.00 mm)
//   - Rear Permanent-Cable Cap (+Z = +21.00 mm): Symmetric [-28.22..+28.22 mm] span at Y = 0.00 mm dead-center!
//     * USB-C Host Upstream w/ precision 0.25 mm HOST datum ring (X = -23.60, Y = 0.00 mm — connects via 120 mm Para Line)
//     * Sink-Mount 2.5GbE RJ45 w/ integrated magnetics (X = -7.80, Y = 0.00 mm)
//     * Sink-Mount HDMI 2.0b 4K60 (X = +9.60, Y = 0.00 mm)
//     * 100W USB-C PD 3.0 Power Input (X = +23.60, Y = 0.00 mm)
//     * 2x Corner-Safe Flush M1.6 Torx T5 Tie-Bolts (X = +-30.80, Y = +3.20 mm — 100% inside flat bevel zone!)
//   - Underside (-Y = -6.50 mm): 4x 0.25 mm recessed Ø6.40 mm circular anti-slip silicone micro-pads.

$fn = 120;
part = "assembly";

W = 68.00;
H = 13.00;
L = 42.00;
WALL_X = 1.65;
WALL_Y = 0.85;
CAP_T = 1.80;
LIP_T = 0.70;
SLEEVE_L = L - 2 * CAP_T; // 38.40 mm

BOLT_X = 30.80;
BOLT_Y = 3.20;

PCB_BOT_Y = -2.58;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -1.58 mm -> ALL front & rear port apertures sit at Y = 0.00 mm dead-center!

module rounded_rect_2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium_2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }
module hdmi_2d(tol = 0.15) { offset(r = tol) polygon(points = [[-5.4, -2.8], [5.4, -2.8], [7.5, -0.7], [7.5, 2.8], [-7.5, 2.8], [-7.5, -0.7]]); }

module sleeve_body() {
    color("#23262A")
    difference() {
        union() {
            difference() {
                linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 2.4);
                linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.2);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L, d = 2.90, center = true);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.75, center = true);
        // Mark #1 Iconic Para Logo (Top-Left, Left-Aligned at X_left = -27.20 mm, 1 : 0.618 dual-bar pocket, 0.22 mm deep)
        translate([-22.20, H/2 - 0.11, -12.60]) cube([10.00, 0.28, 1.35], center = true);
        translate([-24.11, H/2 - 0.11,  -9.75]) cube([ 6.18, 0.28, 1.35], center = true);
        // 4x Recessed Circular Anti-Slip Silicone Micro-Pad Pockets on Bottom (-Y) Face (ZERO sidewall holes!)
        for (fx = [-24.5, 24.5], fz = [-12.5, 12.5])
            translate([fx, -H/2 - 0.05, fz]) rotate([-90, 0, 0]) cylinder(h = 0.28, d = 6.60);
    }
}

module host_cap_3d() {
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.40]) linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.4);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 2.05);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, CAP_T]) cylinder(h = 1.60, d = 2.85);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0.75]) cylinder(h = CAP_T + 2.2, d = 1.30);
        for (ux = [-17.00, 17.00]) {
            translate([ux, 0.00, -0.5])  linear_extrude(height = CAP_T + 1.0) rounded_rect_2d(13.60, 6.05, 0.35);
            translate([ux, 0.00, LIP_T]) linear_extrude(height = CAP_T)       rounded_rect_2d(14.30, 6.65, 0.45);
        }
        translate([0.00, 0.00, -0.5])  linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([0.00, 0.00, LIP_T]) linear_extrude(height = CAP_T)       stadium_2d(10.30, 4.40);
        translate([0.00, 3.35, -0.5])  cylinder(h = CAP_T + 1.0, d = 1.25);
    }
}

module wall_cap_3d() {
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.4);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 2.05);
        }
        for (sx = [-1, 1]) {
            translate([sx * BOLT_X, BOLT_Y, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.70);
            translate([sx * BOLT_X, BOLT_Y, CAP_T - 0.65]) cylinder(h = 0.70, d1 = 1.70, d2 = 2.80);
        }
        translate([-23.60, 0.00, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([-23.60, 0.00, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) stadium_2d(10.30, 4.40);
        difference() {
            translate([-23.60, 0.00, CAP_T - 0.20]) linear_extrude(height = 0.30) stadium_2d(10.75, 4.90);
            translate([-23.60, 0.00, CAP_T - 0.25]) linear_extrude(height = 0.40) stadium_2d(9.90, 4.05);
        }
        translate([-7.80, 0.00, -0.5]) linear_extrude(height = CAP_T + 1.0) rounded_rect_2d(16.15, 11.15, 0.35);
        translate([-7.80, 0.00, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) rounded_rect_2d(16.90, 11.70, 0.45);
        translate([ 9.60, 0.00, -0.5]) linear_extrude(height = CAP_T + 1.0) hdmi_2d(0.15);
        translate([ 9.60, 0.00, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) hdmi_2d(0.65);
        translate([23.60, 0.00, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([23.60, 0.00, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) stadium_2d(10.30, 4.40);
    }
}

module endcaps_2d() {
    translate([-38, 0]) difference() {
        rounded_rect_2d(W, H, 2.4);
        for (ux = [-17.00, 17.00]) translate([ux, 0.00]) rounded_rect_2d(13.60, 6.05, 0.35);
        translate([0.00, 0.00]) stadium_2d(9.24, 3.46);
        translate([0.00, 3.35]) circle(d = 1.25);
    }
    translate([ 38, 0]) difference() {
        rounded_rect_2d(W, H, 2.4);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y]) circle(d = 1.70);
        translate([-23.60, 0.00]) stadium_2d(9.24, 3.46);
        translate([ -7.80, 0.00]) rounded_rect_2d(16.15, 11.15, 0.35);
        translate([  9.60, 0.00]) hdmi_2d(0.15);
        translate([ 23.60, 0.00]) stadium_2d(9.24, 3.46);
    }
}

if (part == "sleeve") sleeve_body();
else if (part == "host_cap") host_cap_3d();
else if (part == "wall_cap") wall_cap_3d();
else if (part == "endcaps_dxf") endcaps_2d();
else {
    sleeve_body();
    color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T]) host_cap_3d();
    color("#1e293b") translate([0, 0,  SLEEVE_L/2]) wall_cap_3d();
    color("#14171c") translate([0, PCB_BOT_Y + 0.50, 0]) cube([64.60, 1.00, 38.40], center = true);
}
