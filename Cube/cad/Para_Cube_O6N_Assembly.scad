// Para Cube Assemble-and-Run Desktop Node / 2-Bay NAS — Purified Compact Edition (128.0 x 128.0 x 70.0 mm)
// Architecture (Out-of-Band NanoKVM externalized to optional Para Hub KVM USB-C pod):
//   1. Top Lid: 100% Solid, Unperforated Dust-Proof Floating-Crown Anodized 6061-T6 Plate + 3.4mm recessed
//      under-eave horizontal exhaust shadow-gap across Left, Right & Rear (zero top holes, zero dust fall-in).
//   2. Front & Side Walls: Minimalist Monolith — Orion O6N at O6N_Y_OFF = +1.80mm so rear ports sit dead-flush at
//      +63.90mm while front overhanging J2 nests inside an internal blind relief pocket (zero front motherboard holes);
//      dual hot-swap 2.5" SATA sleds concealed behind a flush inset Magnetic Front Fascia Door.
//   3. Rear Face: Upper Orion O6N coastline with ±0.15mm profile-contoured stepped cutouts (5-vertex chamfered DP,
//      6-vertex beveled HDMI, Dual USB 3.2, USB 2.0, 2x 2.5GbE; redundant DC 5525 covered) + Lower single pure
//      100W USB-C PD IN (+41.53mm, vertically aligned right beneath DP 1.4!) + PD OK LED (+48.50mm). Zero 3rd RJ45!

$fn = 96;
part = "assembly"; // "assembly", "cutaway", "barrel", "top_lid", "front_door", "bottom_plinth", "sata_sled", "plates_dxf"

W = 128.0;
D = 128.0;
H = 70.0;
WALL = 2.8;
LIP_T = 0.85;
LID_T = 3.4;
PLINTH_T = 3.2;
BARREL_H = 63.4;    // Z in [-31.7, +31.7]; top 3.4mm [+28.3..+31.7] forms recessed under-eave exhaust!
O6N_Y_OFF = 1.80;   // Rear PCB edge at +61.80mm (ports flush at +63.90mm), front J2 inside blind pocket!
O6N_Z = 9.60;       // PCB bottom +9.60mm, PCB top +11.20mm

O6N_HOLES_RIGID = [
    [60.0 -   3.543, O6N_Y_OFF + 60.0 -  18.071],
    [60.0 - 116.500, O6N_Y_OFF + 60.0 -   3.496],
    [60.0 -   3.543, O6N_Y_OFF + 60.0 - 116.410],
    [60.0 -  61.561, O6N_Y_OFF + 60.0 - 116.410],
    [60.0 - 116.520, O6N_Y_OFF + 60.0 - 116.415]
];

module rrect2d(w, d, r) {
    offset(r = r) offset(delta = -r) square([w, d], center = true);
}

module stadium_2d(w, h) {
    if (w >= h) {
        dx = (w - h) / 2.0;
        hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
    } else {
        dy = (h - w) / 2.0;
        hull() { translate([0, -dy]) circle(d = w); translate([0, dy]) circle(d = w); }
    }
}

module hdmi_vert_2d(c = 0.16) {
    offset(r = c) polygon(points = [
        [-2.80,  5.40], [-2.80, -5.40], [-0.70, -7.50],
        [ 2.80, -7.50], [ 2.80,  7.50], [-0.70,  7.50]
    ]);
}

module dp_vert_2d(c = 0.16) {
    offset(r = c) polygon(points = [
        [-2.90,  8.05], [-2.90, -5.60], [-0.45, -8.05],
        [ 2.90, -8.05], [ 2.90,  8.05]
    ]);
}

module rear_wall_aperture(cx, cz) {
    translate([cx, D/2 + 0.5, cz])
        rotate([90, 0, 0])
            linear_extrude(height = WALL + 2.0)
                children(0);
    translate([cx, D/2 - LIP_T, cz])
        rotate([90, 0, 0])
            linear_extrude(height = WALL - LIP_T + 1.2)
                offset(r = 0.70) children(0);
}

module barrel_body() {
    pcb_top = O6N_Z + 1.6; // +11.20 mm
    color("#23262A")
    difference() {
        linear_extrude(height = BARREL_H, center = true) rrect2d(W, D, 7.5);
        linear_extrude(height = BARREL_H + 2.0, center = true) rrect2d(W - 2*WALL, D - 2*WALL, 4.8);

        // 1. Recessed Under-Eave Horizontal Exhaust Shadow-Gap (Z in [+28.3, +31.8]) on Left, Right & Rear
        for (sx = [-1, 1])
            translate([sx*(W/2), 2.0, 30.0]) cube([10.0, D - 32.0, 3.4], center = true);
        translate([0, D/2, 30.0]) cube([W - 32.0, 10.0, 3.4], center = true);

        // 2. Front Face (-Y = -D/2): Internal blind relief pocket for Orion O6N J2 overhang (1.6mm solid outer aluminum intact!)
        translate([-18.0, -D/2 + WALL - 0.6, pcb_top + 4.5]) cube([42.0, 1.5, 11.0], center = true);
        // Flush Recessed Seat for Magnetic Anodized Front Drive-Bay Door (110.0 x 31.0 mm)
        translate([0, -D/2 + 1.05, -3.5]) cube([110.6, 2.3, 31.6], center = true);
        translate([-20.0, -D/2, -3.5]) cube([73.6, 10.0, 27.6], center = true);
        // Flush Power Button Annular Reveal Ring & 2 Micro-Pinhole Status LEDs on upper-front solid fascia
        difference() {
            translate([ 44.0, -D/2 - 0.1, 20.0]) rotate([-90, 0, 0]) cylinder(h = 0.7, d = 8.8);
            translate([ 44.0, -D/2 - 0.2, 20.0]) rotate([-90, 0, 0]) cylinder(h = 0.9, d = 8.1);
        }
        translate([-46.0, -D/2 - 0.5, 20.0]) rotate([-90, 0, 0]) cylinder(h = WALL + 1.5, d = 1.35);
        translate([-41.0, -D/2 - 0.5, 20.0]) rotate([-90, 0, 0]) cylinder(h = WALL + 1.5, d = 1.35);

        // 3. Rear Upper Coastline (+Y = +D/2): 6 Exact-Profile Contoured Ports + Rear PCB edge inner shelf
        translate([0, D/2 - LIP_T - 1.1, O6N_Z + 0.8]) cube([110.0, 2.2, 2.2], center = true);
        rear_wall_aperture(-42.72, pcb_top + 6.80) rrect2d(16.20, 13.60, 0.42); // J5 2.5GbE #2
        rear_wall_aperture(-23.72, pcb_top + 6.80) rrect2d(16.20, 13.60, 0.42); // J6 2.5GbE #1
        rear_wall_aperture( -4.99, pcb_top + 3.80) rrect2d(14.70,  7.30, 0.42); // J10 USB 2.0
        rear_wall_aperture( 12.93, pcb_top + 7.10) rrect2d(14.80, 14.15, 0.42); // CON32 Dual USB 3.2
        rear_wall_aperture( 27.75, pcb_top + 7.50) hdmi_vert_2d(0.16);          // J5000 Vertical HDMI
        rear_wall_aperture( 41.53, pcb_top + 8.00) dp_vert_2d(0.16);            // J9807 Vertical DP
        translate([52.12, D/2 - LIP_T, pcb_top + 5.5])
            rotate([90, 0, 0]) cylinder(h = WALL - LIP_T + 1.2, d = 11.2);      // Blind pocket covering DC 5525

        // 4. Rear Lower Pure 100W USB-C PD Input (Aligned directly under DP 1.4 at X = +41.53mm! Zero 3rd RJ45!)
        rear_wall_aperture( 41.53, -13.50) stadium_2d(9.24, 3.46);
        translate([48.50, D/2 + 0.5, -13.50]) rotate([90, 0, 0]) cylinder(h = WALL + 2.0, d = 1.6);
    }

    color("#2b3038")
    for (pt = O6N_HOLES_RIGID) {
        translate([pt[0], pt[1], O6N_Z - 2.5])
            difference() {
                cylinder(h = 5.0, d = 6.0, center = true);
                cylinder(h = 6.0, d = 2.5, center = true);
            }
    }
}

module top_lid_3d() {
    difference() {
        union() {
            hull() {
                linear_extrude(height = LID_T - 0.75) rrect2d(W, D, 7.5);
                translate([0, 0, LID_T - 0.05]) linear_extrude(height = 0.05) rrect2d(W - 1.3, D - 1.3, 6.8);
            }
            translate([0, 0, -2.0])
                difference() {
                    linear_extrude(height = 2.0) rrect2d(W - 2*WALL - 10.0, D - 2*WALL - 10.0, 3.8);
                    translate([0, 0, -0.5]) linear_extrude(height = 3.0) rrect2d(W - 2*WALL - 16.0, D - 2*WALL - 16.0, 2.8);
                }
        }
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.26 mm deep)
        translate([-39.00, 45.00, LID_T - 0.13]) cube([18.00, 2.40, 0.34], center = true);
        translate([-42.44, 39.50, LID_T - 0.13]) cube([11.12, 2.40, 0.34], center = true);
    }
}

module top_lid_2d() {
    rrect2d(W, D, 7.5);
}

module front_door_3d() {
    difference() {
        cube([110.0, 2.0, 31.0], center = true);
        translate([0, -0.75, -15.5]) rotate([35, 0, 0]) cube([52.0, 2.2, 2.2], center = true);
    }
}

module bottom_plinth_2d() {
    difference() {
        rrect2d(W, D, 7.5);
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx*57.0, sy*57.0]) circle(d = 3.2);
            translate([sx*52.5, sy*52.5]) circle(d = 4.5);
        }
        circle(d = 113.0);
    }
}

module bottom_plinth_3d() {
    union() {
        linear_extrude(height = PLINTH_T) bottom_plinth_2d();
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - 10.5), sy*(D/2 - 10.5), -4.0])
                cylinder(h = 4.0, d1 = 13.0, d2 = 15.0);
    }
}

module sata_sled() {
    color("#475569")
    difference() {
        cube([72.0, 101.0, 11.8], center = true);
        translate([0, 2.5, 1.0]) cube([70.2, 98.5, 11.0], center = true);
    }
}

module internal_parts() {
    color("#065f46") translate([0, O6N_Y_OFF, O6N_Z + 0.8]) cube([120.0, 120.0, 1.6], center = true);
    translate([-20.0, -9.5, -10.0]) sata_sled();
    translate([-20.0, -9.5,   2.8]) sata_sled();
    color("#0f766e") translate([0.0, 45.0, -3.5]) rotate([90, 0, 0]) cube([104.0, 25.0, 1.6], center = true);
    color("#1e293b") translate([0, 0, -23.8]) cube([120.0, 120.0, 15.0], center = true);
}

if (part == "barrel") {
    barrel_body();
} else if (part == "top_lid") {
    top_lid_3d();
} else if (part == "front_door") {
    front_door_3d();
} else if (part == "bottom_plinth") {
    bottom_plinth_3d();
} else if (part == "sata_sled") {
    sata_sled();
} else if (part == "plates_dxf") {
    translate([-70, 0]) top_lid_2d();
    translate([ 70, 0]) bottom_plinth_2d();
} else if (part == "cutaway") {
    difference() {
        barrel_body();
        translate([-W/2, -D/2, 0]) cube([W, D, BARREL_H + 10], center = true);
    }
    internal_parts();
} else {
    barrel_body();
    color("#23262A") translate([0, 0,  BARREL_H/2]) top_lid_3d();
    color("#262b33") translate([0, -D/2 + 1.05, -3.5]) front_door_3d();
    color("#1e293b") translate([0, 0, -BARREL_H/2 - PLINTH_T]) bottom_plinth_3d();
    internal_parts();
}
