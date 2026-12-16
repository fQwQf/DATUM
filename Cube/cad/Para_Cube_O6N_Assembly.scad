// Para Cube Assemble-and-Run Desktop Node / 2-Bay NAS — Monolithic Seamless Edition (128.0 x 128.0 x 70.0 mm)
// Architectural Selection (Cost + Thermal Efficiency + Modular Elegance + Tool-Free Repairability):
//   1. Full-Height 70.00 mm Unibody 6063-T5 Sleeve (Z in [-35.0, +35.0]): ZERO horizontal sandwich seams and ZERO
//      side/front/top exhaust slits. Front, Left, Right, and Top faces form a 100% unbroken obsidian aluminum cube.
//   2. Flush Inset Magnetic Top Lid (Z in [+32.4, +35.0], 2.6 mm 6061-T6): Drops flush inside a 360-deg 2.0 mm top
//      rim with a discreet rear finger-release scoop — 1-second tool-free top access to Orion O6N / Para-Core-P1 & M.2 SSDs.
//   3. Flush Inset Bottom 12015 Plinth + 5.0 mm Recessed Shadow Pedestals (+25% intake curtain = 2,280 mm^2): Standard
//      off-the-shelf 120x120x15 mm silent PWM fan + dual internal sidewall vertical bypass flutes (+246 mm^2) + expanded
//      24.6 mm tall upper heatsink chamber (+20% headroom).
//   4. Rear-Only Recessed 28-Fin Precision Vertical Stadium Grille (592 mm^2 net area, Z in [+24.9, +32.7]) + internal
//      45-deg sight-shield louver underneath an unbroken 2.30 mm 360-deg upper rear frame (zero ugly lid-seam crack).

$fn = 96;
part = "assembly"; // "assembly", "cutaway", "barrel", "top_lid", "front_door", "bottom_plinth", "sata_sled", "plates_dxf"

W = 128.0;
D = 128.0;
H = 70.0;
WALL = 2.8;
RIM_T = 2.0;        // Continuous 360-deg top/bottom outer sleeve rim thickness enclosing flush inset lid & plinth
LIP_T = 0.85;
LID_T = 2.6;        // Flush inset top lid: Z in [+32.40, +35.00]
PLINTH_T = 2.2;     // Flush inset bottom plinth: Z in [-35.00, -32.80], plus 5.0 mm recessed shadow pedestals
BARREL_H = 70.0;    // Full 70.00 mm monolithic sidewall height: Z in [-35.00, +35.00]
FOOT_H = 5.0;       // Recessed 5.00 mm shadow-gap intake elevation (Z_min = -40.00 mm)
O6N_Y_OFF = 1.80;   // Rear PCB edge at +61.80 mm (ports flush at +63.90 mm), front J2 inside blind relief pocket
O6N_Z = 6.20;       // Optimized Z datum: PCB bottom +6.20 mm, PCB top +7.80 mm -> 24.60 mm tall upper heatsink chamber!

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
    pcb_top = O6N_Z + 1.6; // +7.80 mm
    color("#23262A")
    difference() {
        // Full 70.00 mm monolithic outer aluminum sleeve with subtle 0.45 mm top/bottom outer bevel
        hull() {
            linear_extrude(height = BARREL_H - 0.9, center = true) rrect2d(W, D, 7.5);
            linear_extrude(height = BARREL_H, center = true) rrect2d(W - 0.9, D - 0.9, 7.05);
        }

        // Main inner cavity (122.4 x 122.4 mm)
        linear_extrude(height = BARREL_H + 2.0, center = true) rrect2d(W - 2*WALL, D - 2*WALL, 4.8);

        // Top inset rabbet for flush magnetic top lid (Z in [+32.40, +35.10], leaving unbroken 2.0 mm 360-deg rim!)
        translate([0, 0, BARREL_H/2 - LID_T])
            linear_extrude(height = LID_T + 0.5) rrect2d(W - 2*RIM_T, D - 2*RIM_T, 5.5);

        // Bottom inset rabbet for flush 12015 fan plinth (Z in [-35.10, -32.80], leaving unbroken 2.0 mm 360-deg rim!)
        translate([0, 0, -BARREL_H/2 - 0.5])
            linear_extrude(height = PLINTH_T + 0.5) rrect2d(W - 2*RIM_T, D - 2*RIM_T, 5.5);

        // Internal Vertical Sidewall Bypass Flutes (+246 mm^2 extra inter-chamber airflow past 120x120 PCB; 1.3 mm solid outer wall intact!)
        for (sx = [-1, 1])
            translate([sx*(W/2 - WALL + 0.65), 5.0, O6N_Z + 0.8])
                cube([1.7, 82.0, 16.0], center = true);

        // 1. Rear-Only Recessed 28-Fin Precision Vertical Stadium Micro-Grille (Z in [+24.90, +32.70], X in [-53.3, +53.3])
        //    Front, Left, Right have ZERO exhaust slots; Rear preserves a solid 2.30 mm continuous upper bridge [+32.70..+35.00]!
        translate([0, D/2 - 0.25, 28.80])
            rotate([90, 0, 0])
                linear_extrude(height = 0.80)
                    rrect2d(109.6, 8.5, 1.8);
        for (i = [0 : 27]) {
            gx = (-13.5 + i) * 3.95;
            rear_wall_aperture(gx, 28.80) stadium_2d(2.95, 7.80);
        }
        // Discreet rear-center finger-tip release bevel at Z = +35.00 mm for 1-second tool-free magnetic lid lift
        translate([0, D/2 - RIM_T, BARREL_H/2])
            rotate([38, 0, 0]) cube([24.0, 2.6, 2.2], center = true);

        // 2. Front Face (-Y = -D/2): Internal blind relief pocket for Orion O6N J2 overhang (1.6mm solid outer skin intact!)
        translate([-18.0, -D/2 + WALL - 0.6, pcb_top + 4.5]) cube([42.0, 1.5, 11.0], center = true);
        // Flush Recessed Seat for Magnetic Anodized Front Drive-Bay Door (110.0 x 28.0 mm at Z = -5.75 mm)
        translate([0, -D/2 + 1.05, -5.75]) cube([110.6, 2.3, 28.6], center = true);
        translate([-20.0, -D/2, -5.75]) cube([73.6, 10.0, 24.6], center = true);
        // Flush Power Button Annular Reveal Ring & 2 Micro-Pinhole Status LEDs on upper-front solid fascia (Z = +21.50 mm)
        difference() {
            translate([ 44.0, -D/2 - 0.1, 21.5]) rotate([-90, 0, 0]) cylinder(h = 0.7, d = 8.8);
            translate([ 44.0, -D/2 - 0.2, 21.5]) rotate([-90, 0, 0]) cylinder(h = 0.9, d = 8.1);
        }
        translate([-46.0, -D/2 - 0.5, 21.5]) rotate([-90, 0, 0]) cylinder(h = WALL + 1.5, d = 1.35);
        translate([-41.0, -D/2 - 0.5, 21.5]) rotate([-90, 0, 0]) cylinder(h = WALL + 1.5, d = 1.35);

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

        // 4. Rear Lower Pure 100W USB-C PD Input (Aligned directly under DP 1.4 at X = +41.53 mm, Z = -15.50 mm)
        rear_wall_aperture( 41.53, -15.50) stadium_2d(9.24, 3.46);
        translate([48.50, D/2 + 0.5, -15.50]) rotate([90, 0, 0]) cylinder(h = WALL + 2.0, d = 1.6);
    }

    // 4 Corner N52 Magnet & Bottom Plinth Screw Bosses inside cavity corners
    color("#2b3038")
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx*(W/2 - WALL - 3.0), sy*(D/2 - WALL - 3.0), 0]) {
            translate([0, 0, BARREL_H/2 - LID_T - 3.0])
                difference() {
                    cylinder(h = 6.0, d = 7.4, center = true);
                    translate([0, 0, 1.0]) cylinder(h = 4.4, d = 5.15, center = true);
                }
            translate([0, 0, -BARREL_H/2 + PLINTH_T + 3.5])
                difference() {
                    cylinder(h = 7.0, d = 7.2, center = true);
                    cylinder(h = 8.0, d = 2.5, center = true);
                }
        }
    }

    // 5 Official Orion O6N Asymmetric M3 Standoffs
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
    lid_w = W - 2*RIM_T - 0.30; // 123.70 mm flush inset plate (0.15 mm hairline per-side reveal)
    difference() {
        union() {
            linear_extrude(height = LID_T) rrect2d(lid_w, lid_w, 5.35);
            translate([0, 0, -1.8])
                difference() {
                    linear_extrude(height = 1.8) rrect2d(W - 2*WALL - 10.0, D - 2*WALL - 10.0, 3.8);
                    translate([0, 0, -0.5]) linear_extrude(height = 2.8) rrect2d(W - 2*WALL - 16.0, D - 2*WALL - 16.0, 2.8);
                }
        }
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.26 mm deep)
        translate([-39.00, 45.00, LID_T - 0.13]) cube([18.00, 2.40, 0.34], center = true);
        translate([-42.44, 39.50, LID_T - 0.13]) cube([11.12, 2.40, 0.34], center = true);
        // 4 Corner underside N52 magnet pockets
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - WALL - 3.0), sy*(D/2 - WALL - 3.0), -0.1])
                cylinder(h = 1.8, d = 5.15);
    }
}

module top_lid_2d() {
    rrect2d(W - 2*RIM_T - 0.30, D - 2*RIM_T - 0.30, 5.35);
}

module front_door_3d() {
    difference() {
        cube([110.0, 2.0, 28.0], center = true);
        translate([0, -0.75, -14.0]) rotate([35, 0, 0]) cube([52.0, 2.2, 2.2], center = true);
    }
}

module bottom_plinth_2d() {
    pl_w = W - 2*RIM_T - 0.30; // 123.70 mm flush inset bottom plinth
    difference() {
        rrect2d(pl_w, pl_w, 5.35);
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx*(W/2 - WALL - 3.0), sy*(D/2 - WALL - 3.0)]) circle(d = 3.2);
            translate([sx*52.5, sy*52.5]) circle(d = 4.5);
        }
        circle(d = 113.0);
    }
}

module bottom_plinth_3d() {
    union() {
        linear_extrude(height = PLINTH_T) bottom_plinth_2d();
        // 5.0 mm Recessed Shadow Intake Pedestals (inset 11.5 mm from outer wall for floating monolith look & +25% airflow!)
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - 11.5), sy*(D/2 - 11.5), -FOOT_H])
                cylinder(h = FOOT_H, d1 = 13.5, d2 = 15.8);
    }
}

module sata_sled() {
    color("#475569")
    difference() {
        cube([72.0, 101.0, 10.6], center = true);
        translate([0, 2.5, 0.9]) cube([70.2, 98.5, 9.8], center = true);
    }
}

module internal_parts() {
    color("#065f46") translate([0, O6N_Y_OFF, O6N_Z + 0.8]) cube([120.0, 120.0, 1.6], center = true);
    translate([-20.0, -9.5, -11.6]) sata_sled();
    translate([-20.0, -9.5,   0.1]) sata_sled();
    color("#0f766e") translate([0.0, 45.0, -5.75]) rotate([90, 0, 0]) cube([104.0, 23.0, 1.6], center = true);
    color("#1e293b") translate([0, 0, -25.1]) cube([120.0, 120.0, 15.0], center = true);
    // Internal 45-deg Matte Anodized Sight-Shield & Acoustic Deflector Louver behind the 28-fin rear grille
    color("#181b20") translate([0, D/2 - WALL - 2.4, 27.6]) rotate([-42, 0, 0]) cube([108.0, 1.2, 6.2], center = true);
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
    color("#23262A") translate([0, 0,  BARREL_H/2 - LID_T]) top_lid_3d();
    color("#262b33") translate([0, -D/2 + 1.05, -5.75]) front_door_3d();
    color("#1e293b") translate([0, 0, -BARREL_H/2]) bottom_plinth_3d();
    internal_parts();
}
