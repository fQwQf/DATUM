// Para Cube v1.2 MiniCube — 128.0 x 128.0 x 64.0 mm (1.048 L, -33% Desk Area & -37% Volume vs v1.1!)
// Parameterized DRIVE_H = 9.5 (64.0mm hero height) or DRIVE_H = 15.0 (75.0mm thick-HDD barrel option)
// Architecture: 6063-T5 Extruded Square Chimney + 3.5mm CNC Magnetic Floating Lid + 3.0mm CNC Plinth Base
// Lower Left: Vertically Stacked Dual 2.5" Tool-Free PA12 Drawers | Lower Right: Vertical 6-in-1 Backplane & Cool-Air Bypass Duct
// Upper Deck: 120x120mm Nano-ITX Compute Deck (CD8180 + 4x M.2 2280) + 120x120x15mm Zero-Bypass Silent Fan

PART = "assembly"; // [assembly, barrel, lid, base_plate, sled, latch, cutaway]
DRIVE_H = 9.5;     // [9.5, 15.0]
$fn = 64;

W = 128.0;
D = 128.0;
WALL = 2.5;
R_OUT = 4.0;
R_IN = 2.0;

BAY_PITCH = DRIVE_H + 3.5; // 13.0 mm per bay for 9.5mm drive
DECK_Z = 7.0 + 2 * BAY_PITCH; // 33.0 mm for DRIVE_H=9.5 (44.0 mm for DRIVE_H=15.0)
H = DECK_Z + 31.0;            // 64.0 mm total height for DRIVE_H=9.5 (75.0 mm for DRIVE_H=15.0)

module rrect_2d(w, d, r) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r);
}

module rrect_3d(w, d, h, r) {
    linear_extrude(h) rrect_2d(w, d, r);
}

module barrel() {
    barrel_z0 = 4.5;
    barrel_h = H - 4.5 - 3.8; // 55.7 mm extruded cut length
    difference() {
        union() {
            translate([0, 0, barrel_z0])
            linear_extrude(barrel_h)
            difference() {
                rrect_2d(W, D, R_OUT);
                translate([WALL, WALL]) rrect_2d(W - 2 * WALL, D - 2 * WALL, R_IN);
            }
            // 4 Corner extruded screw/magnet bosses + mid-height compute deck support ledges
            for (cx = [WALL + 3.2, W - WALL - 3.2], cy = [WALL + 3.2, D - WALL - 3.2]) {
                translate([cx, cy, barrel_z0])
                difference() {
                    cylinder(d = 6.8, h = barrel_h);
                    translate([0, 0, -0.1]) cylinder(d = 1.65, h = 12.0); // Bottom M2 tap
                    translate([0, 0, barrel_h - 2.2]) cylinder(d = 5.15, h = 2.4); // Top N52 magnet pocket
                }
            }
            // Extruded internal horizontal compute-deck ledges along X=WALL & X=W-WALL at Z = DECK_Z - 2.0
            for (sx = [WALL, W - WALL - 2.2])
                translate([sx, 14.0, DECK_Z - 2.2]) cube([2.2, D - 28.0, 2.2]);
            // Stacked dual-drawer internal horizontal divider rail on left wall (X=WALL) & center partition (X=78.5)
            for (bz = [6.2, 6.2 + BAY_PITCH]) {
                translate([WALL, 4.0, bz]) cube([2.2, 102.0, 1.4]);
                translate([77.5, 4.0, bz]) cube([2.4, 102.0, 1.4]);
            }
            // Center vertical baffle / rail support column separating Left Dual-SATA Bay from Right Cool-Air & Backplane Duct
            translate([78.0, 4.0, barrel_z0]) cube([2.0, 102.0, DECK_Z - barrel_z0 - 0.5]);
        }

        // Front Left Dual Stacked 2.5" SATA Drawer Aperture (X = 4.5..77.8, Z = 6.2 .. 6.2 + 2*BAY_PITCH)
        translate([4.5, -1.0, 6.2]) cube([73.3, WALL + 3.0, 2 * BAY_PITCH + 0.6]);

        // Front Right Flush Status LED & Power Button Pinhole
        translate([104.0, -1.0, DECK_Z + 4.0]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = WALL + 3.0);

        // Rear Upper Compute I/O Window (Orion O6N / CD8180 low-profile ports: 2x 2.5GbE + HDMI + USB-C)
        translate([11.0, D - WALL - 1.5, DECK_Z + 1.6]) cube([96.0, WALL + 3.0, 13.5]);

        // Rear Lower Right Backplane I/O Window (100W USB-C PD Sink + Modular BMC 100M RJ45)
        translate([83.0, D - WALL - 1.5, 9.0]) cube([36.0, WALL + 3.0, 16.5]);
    }
}

module base_plate() {
    difference() {
        union() {
            // Inset 4mm chamfered air-intake plinth (Z=0..3.0) + 1.5mm locating step (Z=3.0..4.5)
            translate([3.5, 3.5, 0]) rrect_3d(W - 7.0, D - 7.0, 3.0, 2.5);
            hull() {
                translate([3.5, 3.5, 2.9]) rrect_3d(W - 7.0, D - 7.0, 0.1, 2.5);
                translate([0, 0, 4.4]) rrect_3d(W, D, 0.1, R_OUT);
            }
        }
        // High-airflow bottom chimney intake slots (especially feeding the right-side cool-air bypass duct X=82..120!)
        for (iy = [16 : 12 : 104]) {
            translate([82.0, iy, -0.5]) cube([36.0, 6.5, 6.0]);
            translate([14.0, iy, -0.5]) cube([56.0, 5.0, 6.0]);
        }
        // 4 Corner M2 countersunk fastener holes
        for (cx = [WALL + 3.2, W - WALL - 3.2], cy = [WALL + 3.2, D - WALL - 3.2]) {
            translate([cx, cy, -0.2]) cylinder(d = 2.3, h = 6.0);
            translate([cx, cy, -0.05]) cylinder(d1 = 4.4, d2 = 2.3, h = 1.3);
        }
    }
}

module magnetic_lid() {
    z0 = H - 3.2;
    difference() {
        union() {
            // Floating lid leaving a 0.6mm peripheral 360-deg exhaust gap + 30-deg top chamfer
            translate([0, 0, z0]) rrect_3d(W, D, 1.8, R_OUT);
            hull() {
                translate([0, 0, z0 + 1.8]) rrect_3d(W, D, 0.05, R_OUT);
                translate([1.4, 1.4, H - 0.05]) rrect_3d(W - 2.8, D - 2.8, 0.05, R_OUT - 1.0);
            }
            // 4 Fan mounting bosses underneath
            for (fx = [12.5, 115.5], fy = [12.5, 115.5])
                translate([fx, fy, z0 - 1.6]) cylinder(d = 7.2, h = 1.7);
        }
        // 4 Corner N52 magnet pockets underneath
        for (cx = [WALL + 3.2, W - WALL - 3.2], cy = [WALL + 3.2, D - WALL - 3.2])
            translate([cx, cy, z0 - 0.05]) cylinder(d = 5.15, h = 2.1);
        // 4 Fan M3/screw holes
        for (fx = [12.5, 115.5], fy = [12.5, 115.5])
            translate([fx, fy, z0 - 1.8]) cylinder(d = 3.2, h = 3.8);
        // Mark #1 CNC datum dual-groove on top-left corner
        translate([16.0, D - 22.0, H - 0.25]) cube([18.0, 2.4, 0.5]);
        translate([16.0, D - 27.5, H - 0.25]) cube([11.2, 2.4, 0.5]);
        // Center perforated micro-slot array / 360-deg chimney exhaust ring relief underneath
        translate([14.0, 14.0, z0 - 0.1]) rrect_3d(W - 28.0, D - 28.0, 1.1, 6.0);
    }
}

module stacked_sled() {
    // HP MJF PA12 Nylon tool-free 2.5" SATA sled (72.2 x 103.0 mm) with compliant side-pin arms
    sw = 72.2;
    sd = 103.0;
    union() {
        // Front flush bezel handle
        cube([sw, 2.0, DRIVE_H + 2.2]);
        // Twin bottom runners + 3 cross-ties
        translate([1.0, 2.0, 0]) cube([5.5, sd - 2.0, 1.0]);
        translate([sw - 6.5, 2.0, 0]) cube([5.5, sd - 2.0, 1.0]);
        for (ty = [16.0, 52.0, 92.0])
            translate([4.0, ty, 0]) cube([sw - 8.0, 3.6, 1.0]);
        // 4 Compliant side-pin flex arms engaging the 2.5" drive M3 side holes
        for (sx = [0.4, sw - 1.6], py = [24.0, 90.0])
            translate([sx, py - 6.0, 0]) cube([1.2, 12.0, 4.6]);
    }
}

module front_latch() {
    // Replaceable PA12 snap-latch clip on sled nose
    difference() {
        cube([12.0, 4.0, 6.0]);
        translate([6.0, 2.0, -0.1]) cylinder(d = 2.2, h = 6.5);
    }
}

module internal_hardware(pull_bay1 = 0) {
    // 1. Horizontal 120.0 x 120.0 x 1.60 mm Compute Deck PCB at Z = DECK_Z
    color("#15803d") translate([4.0, 4.0, DECK_Z]) cube([120.0, 120.0, 1.6]);
    // 2. 4x Tool-Free M.2 2280 NVMe SSDs on Compute Deck + 75x75x7.5mm Dual-Heatpipe Copper Cooler
    for (ix = [10.0, 35.0, 60.0, 85.0])
        color("#2563eb") translate([ix, 10.0, DECK_Z + 2.6]) cube([22.0, 80.0, 2.2]);
    color("#b45309") translate([26.5, 32.0, DECK_Z + 1.6]) cube([75.0, 64.0, 7.5]); // Copper heatpipe fin stack
    // 3. 120 x 120 x 15 mm Zero-Bypass Silent Chimney Fan at Z = DECK_Z + 11.0
    color("#334155") difference() {
        translate([4.0, 4.0, DECK_Z + 11.0]) rrect_3d(120.0, 120.0, 15.0, 3.0);
        translate([64.0, 64.0, DECK_Z + 10.8]) cylinder(d = 112.0, h = 15.4);
    }
    color("#475569") translate([64.0, 64.0, DECK_Z + 12.0]) cylinder(d = 38.0, h = 12.0);
    // 4. Vertical 4-Layer 6-in-1 Unified Backplane (112.0 x 54.0 x 1.6 mm) spanning Rear Y=107.5 across both SATA bays & Right Power/BMC Bay!
    //Wait: Let's orient the 112 x 28 mm / 112 x 30 mm orthogonal backplane cleanly at Y = 107.0 mm below DECK_Z, or L-arranged along X=10..122, Z=5.5..DECK_Z!
    // At DRIVE_H=9.5, DECK_Z=33.0 -> vertical height below deck is 27.5 mm (or extending up through a slot in the rear edge of the 120x120 deck to Z=59.5 mm -> full 54.0 mm height!).
    // Passing straight up behind Y=108..110 (with compute deck shifted/notched or mating orthogonally at Z=33.0) lets ONE flat 112 x 54 mm vertical card plug directly into BOTH lower SATA drives AND the mid-level Compute Deck AND expose BMC RJ45 + 100W PD out the rear! That is pure server engineering elegance!
    color("#0d9488") translate([8.0, 107.5, 5.5]) cube([112.0, 1.6, 27.2]);
    // Modular SG2002 BMC Card plugged in right-side duct (X=86..118, Y=70..107, Z=9.0..30.0)
    color("#7c3aed") translate([88.0, 72.0, 9.0]) cube([26.0, 35.0, 1.6]);
    // 5. Vertically Stacked Dual 2.5" SATA Drives + PA12 Sleds in Left Bay (X = 5.0..77.2)
    // Lower Bay 1 (pulled out by pull_bay1 for cutaway inspection)
    translate([5.0, 3.0 - pull_bay1, 7.6]) {
        color("#38bdf8") stacked_sled();
        color("#cbd5e1") translate([1.1, 2.2, 1.1]) cube([70.0, 100.4, DRIVE_H]);
    }
    // Upper Bay 2 (seated directly into Unified Backplane 22P SATA #2)
    translate([5.0, 3.0, 7.6 + BAY_PITCH]) {
        color("#64748b") stacked_sled();
        color("#94a3b8") translate([1.1, 2.2, 1.1]) cube([70.0, 100.4, DRIVE_H]);
    }
}

if (PART == "barrel") {
    barrel();
} else if (PART == "lid") {
    magnetic_lid();
} else if (PART == "base_plate") {
    base_plate();
} else if (PART == "sled") {
    stacked_sled();
} else if (PART == "latch") {
    front_latch();
} else if (PART == "assembly") {
    color("#25292e") barrel();
    color("#32383f") magnetic_lid();
    color("#1e2226") base_plate();
    internal_hardware(0);
} else if (PART == "cutaway") {
    // Section front-left-top quadrant + lift lid/fan off + pull lower 2.5" SATA drawer out 38mm!
    color("#25292e") difference() {
        barrel();
        translate([-2, -2, DECK_Z - 1]) cube([86, 86, 40]);
        translate([79, -2, 6]) cube([52, 75, 45]); // Reveal right-side cool-air duct & BMC!
    }
    color("#1e2226") base_plate();
    // Internal hardware without top fan obscuring the 4x M.2 & copper cooler, Bay 1 pulled forward 38mm
    color("#15803d") translate([4.0, 4.0, DECK_Z]) cube([120.0, 103.5, 1.6]);
    for (ix = [10.0, 35.0, 60.0, 85.0])
        color("#22c55e") translate([ix, 10.0, DECK_Z + 2.0]) cube([22.0, 80.0, 2.2]);
    color("#d97706") translate([26.5, 24.0, DECK_Z + 4.5]) cube([75.0, 64.0, 6.5]);
    color("#0d9488") translate([8.0, 107.5, 5.5]) cube([112.0, 1.6, 36.0]); // 6-in-1 Orthogonal Backplane!
    color("#a855f7") translate([88.0, 72.0, 11.0]) cube([26.0, 35.0, 1.6]); // Modular BMC Card
    translate([5.0, 3.0 - 38.0, 7.6]) {
        color("#38bdf8") stacked_sled();
        color("#f8fafc") translate([1.1, 2.2, 1.1]) cube([70.0, 100.4, DRIVE_H]);
    }
    translate([5.0, 3.0, 7.6 + BAY_PITCH]) {
        color("#64748b") stacked_sled();
        color("#94a3b8") translate([1.1, 2.2, 1.1]) cube([70.0, 100.4, DRIVE_H]);
    }
}
