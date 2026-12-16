// Para Hub Iso (Miniaturized Gum-Stick Edition) — USB-C to 2.5kV Isolated CAN-FD / RS-485 / UART Pod
// Outer Envelope: 56.00 x 32.00 x 10.50 mm (18.8 cm^3 — reduced 70.7% from 64.2 cm^3; shares 32.0 x 10.5 mm extrusion die with Para Hub KVM!)
// Houses: Double-sided Matte-Black Para_Hub_Iso_2L (52.40 x 28.60 x 1.00 mm, enforced 7.00 mm all-layer copper-free isolation moat) in mid slide rail.
//   - Host Cap  (-Z = -28.00 mm): Zero-Screw Upstream Face w/ USB-C Host (X = 0.00, Y = +1.03 mm) + ACT green LED (X = +8.10 mm).
//   - Field Cap (+Z = +28.00 mm): 7-Pin Phoenix Contact 1778816 terminal window (23.10 x 4.45 mm at X = 0.00, Y = +1.55 mm)
//     + 2x corner-safe M1.6 Torx T5 tie-bolts at (+-11.80, -2.55 mm — 100% clear of R=2.2 outer corner bevels!).

$fn = 120;
part = "assembly";

W = 32.00;
H = 10.50;
L = 56.00;
WALL_X = 1.30;
WALL_Y = 0.90;
CAP_T = 1.80;
LIP_T = 0.70;
SLEEVE_L = L - 2 * CAP_T; // 52.40 mm

BOLT_X = 11.80;
BOLT_Y = -2.55;

PCB_BOT_Y = -1.55;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -0.55 mm

module rounded_rect_2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium_2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }

module sleeve_body() {
    color("#23262A")
    difference() {
        union() {
            difference() {
                linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 2.2);
                linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.1);
            }
            for (sx = [-1, 1]) {
                translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L, d = 2.75, center = true);
                translate([sx * (W/2 - WALL_X - 0.55), PCB_BOT_Y - 0.35, 0]) cube([1.1, 0.70, SLEEVE_L - 1.6], center = true);
            }
        }
        // 2.5kV Galvanic Isolation Band Ring etched around Z = +0.3mm matching PCB 7.00mm moat!
        difference() {
            translate([0, 0, 0.3]) linear_extrude(height = 0.55, center = true) rounded_rect_2d(W + 0.4, H + 0.4, 2.2);
            translate([0, 0, 0.3]) linear_extrude(height = 0.90, center = true) rounded_rect_2d(W - 0.50, H - 0.50, 1.95);
        }
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.22 mm deep)
        translate([-7.10,  H/2 - 0.11, -18.50]) cube([8.20, 0.28, 1.15], center = true);
        translate([-8.665, H/2 - 0.11, -15.95]) cube([5.07, 0.28, 1.15], center = true);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.35, center = true);
    }
}

module host_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58; // +1.03 mm
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.40]) linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.2);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 1.85);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, CAP_T]) cylinder(h = 1.60, d = 2.70);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0.75]) cylinder(h = CAP_T + 2.2, d = 1.30);
        translate([0.00, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([0.00, usbc_cy, LIP_T]) linear_extrude(height = CAP_T) stadium_2d(10.2, 4.3);
        difference() {
            translate([0.00, usbc_cy, -0.05]) linear_extrude(height = 0.25) stadium_2d(10.70, 4.85);
            translate([0.00, usbc_cy, -0.10]) linear_extrude(height = 0.40) stadium_2d(9.85, 4.00);
        }
        translate([8.10, usbc_cy, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.30);
    }
}

module field_cap_3d() {
    phx_cy = PCB_TOP_Y + 2.10; // +1.55 mm
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.2);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 1.85);
        }
        for (sx = [-1, 1]) {
            translate([sx * BOLT_X, BOLT_Y, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.65);
            translate([sx * BOLT_X, BOLT_Y, CAP_T - 0.60]) cylinder(h = 0.65, d1 = 1.65, d2 = 2.65);
        }
        translate([0.00, phx_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) rounded_rect_2d(23.10, 4.45, 0.35);
        translate([0.00, phx_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) rounded_rect_2d(23.90, 5.10, 0.50);
    }
}

module endcaps_2d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    phx_cy = PCB_TOP_Y + 2.10;
    translate([-20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        translate([0.00, usbc_cy]) stadium_2d(9.24, 3.46);
        translate([8.10, usbc_cy]) circle(d = 1.30);
    }
    translate([ 20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y]) circle(d = 1.65);
        translate([0.00, phx_cy]) rounded_rect_2d(23.10, 4.45, 0.35);
    }
}

if (part == "sleeve") sleeve_body();
else if (part == "host_cap") host_cap_3d();
else if (part == "field_cap") field_cap_3d();
else if (part == "endcaps_dxf") endcaps_2d();
else {
    sleeve_body();
    color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T]) host_cap_3d();
    color("#1e293b") translate([0, 0,  SLEEVE_L/2]) field_cap_3d();
    color("#14171c") translate([0, PCB_BOT_Y + 0.50, 0]) cube([28.60, 1.00, 52.40], center = true);
}
