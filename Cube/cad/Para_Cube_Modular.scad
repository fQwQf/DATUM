// Para Cube MP Modular Reference — 128.0 x 128.0 x 70.0 mm Seamless Monolith (Para-Core-P1 + Compute Deck 4L)
// Unified with EVT O6N Industrial Design:
//   - Full-height 70.0 mm 6063-T5 outer sleeve with ZERO front/left/right/top slots or horizontal sandwich seams
//   - Flush inset 6061-T6 magnetic solid top lid (1-second tool-free M.2 & Para-Core-P1 top maintenance)
//   - Bottom 12015 silent chimney fan + 5.0 mm recessed shadow pedestals + Rear-only 28-fin precision vertical stadium grille

PART = "assembly"; // [assembly, barrel, lid, base_plate, sled, latch, cutaway]
DRIVE_H = 9.5;     // [7.0, 9.5]
$fn = 64;

W = 128.0;
D = 128.0;
H = 70.0;
WALL = 2.8;
RIM_T = 2.0;
LID_T = 2.6;
PLINTH_T = 2.2;
R_OUT = 7.5;
R_IN = 4.8;

BAY_PITCH = DRIVE_H + 2.2; // 11.7 mm per bay
DECK_Z = 41.2;             // Compute deck Z from barrel bottom (0..70) -> 26.2 mm upper chamber!

module rrect_2d(w, d, r) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r);
}

module rrect_3d(w, d, h, r) {
    linear_extrude(h) rrect_2d(w, d, r);
}

module stadium_2d(w, h) {
    dy = (h - w) / 2.0;
    hull() { translate([0, -dy]) circle(d = w); translate([0, dy]) circle(d = w); }
}

module barrel() {
    difference() {
        union() {
            rrect_3d(W, D, H, R_OUT);
        }
        translate([WALL, WALL, -1.0]) rrect_3d(W - 2 * WALL, D - 2 * WALL, H + 2.0, R_IN);
        // Top & Bottom flush inset rabbets (leaving continuous 360-deg 2.0 mm outer sleeve rim)
        translate([RIM_T, RIM_T, H - LID_T]) rrect_3d(W - 2 * RIM_T, D - 2 * RIM_T, LID_T + 0.5, 5.5);
        translate([RIM_T, RIM_T, -0.5]) rrect_3d(W - 2 * RIM_T, D - 2 * RIM_T, PLINTH_T + 0.5, 5.5);

        // Front Left Dual Stacked 2.5" SATA Drawer Aperture & Flush Magnetic Door Seat
        translate([8.7, -0.5, 15.0]) cube([110.6, 2.3, 28.6]);
        translate([12.0, -1.0, 16.8]) cube([73.6, WALL + 3.0, 24.6]);

        // Front Upper Flush Power Button & Status Micro-LEDs
        translate([108.0, -1.0, 56.5]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = WALL + 3.0);

        // Rear Upper Compute I/O Window (2x 2.5GbE + USB 3.2 + HDMI + DP 1.4)
        translate([13.0, D - WALL - 1.5, DECK_Z + 1.6]) cube([102.0, WALL + 3.0, 15.2]);

        // Rear-Only Recessed 28-Fin Precision Vertical Stadium Grille (unbroken 2.3 mm top aluminum bridge!)
        for (i = [0 : 27]) {
            gx = W / 2 + (-13.5 + i) * 3.95;
            translate([gx, D + 0.5, 63.8])
                rotate([90, 0, 0]) linear_extrude(WALL + 2.0) stadium_2d(2.95, 7.80);
        }

        // Rear Lower Single 100W USB-C PD Aperture
        translate([101.0, D - WALL - 1.5, 18.0]) cube([9.4, WALL + 3.0, 3.6]);
    }
}

module base_plate() {
    pl_w = W - 2 * RIM_T - 0.30;
    difference() {
        union() {
            translate([RIM_T + 0.15, RIM_T + 0.15, 0]) rrect_3d(pl_w, pl_w, PLINTH_T, 5.35);
            for (sx = [11.5, W - 11.5], sy = [11.5, D - 11.5])
                translate([sx, sy, -5.0]) cylinder(h = 5.0, d1 = 13.5, d2 = 15.8);
        }
        translate([W / 2, D / 2, -0.5]) cylinder(d = 113.0, h = PLINTH_T + 1.0);
    }
}

module magnetic_lid() {
    pl_w = W - 2 * RIM_T - 0.30;
    z0 = H - LID_T;
    difference() {
        translate([RIM_T + 0.15, RIM_T + 0.15, z0]) rrect_3d(pl_w, pl_w, LID_T, 5.35);
        translate([16.0, D - 22.0, H - 0.25]) cube([18.0, 2.4, 0.5]);
        translate([16.0, D - 27.5, H - 0.25]) cube([11.12, 2.4, 0.5]);
    }
}

module stacked_sled() {
    sw = 72.2;
    sd = 103.0;
    union() {
        cube([sw, 2.0, DRIVE_H + 1.2]);
        translate([1.0, 2.0, 0]) cube([5.5, sd - 2.0, 1.0]);
        translate([sw - 6.5, 2.0, 0]) cube([5.5, sd - 2.0, 1.0]);
        for (ty = [16.0, 52.0, 92.0])
            translate([4.0, ty, 0]) cube([sw - 8.0, 3.6, 1.0]);
    }
}

module front_latch() {
    difference() {
        cube([12.0, 4.0, 6.0]);
        translate([6.0, 2.0, -0.1]) cylinder(d = 2.2, h = 6.5);
    }
}

module internal_hardware(pull_bay1 = 0) {
    // Bottom 120 x 120 x 15 mm Silent Chimney Fan
    color("#334155") translate([4.0, 4.0, 2.4]) rrect_3d(120.0, 120.0, 15.0, 3.0);
    // Horizontal 120 x 120 mm Compute Deck + Para-Core-P1 + 4x M.2 2280 + Skived Copper Heatsink
    color("#15803d") translate([4.0, 4.0, DECK_Z]) cube([120.0, 120.0, 1.6]);
    for (ix = [10.0, 35.0, 60.0, 85.0])
        color("#2563eb") translate([ix, 10.0, DECK_Z + 2.4]) cube([22.0, 80.0, 2.2]);
    color("#b45309") translate([26.5, 32.0, DECK_Z + 1.6]) cube([75.0, 64.0, 14.0]);
    // Orthogonal 4L Power & Dual-SATA Backplane
    color("#0d9488") translate([12.0, 107.5, 18.0]) cube([104.0, 1.6, 23.0]);
    // Dual Stacked 2.5" SATA Sleds
    translate([12.5, 4.0 - pull_bay1, 18.0]) {
        color("#38bdf8") stacked_sled();
        color("#cbd5e1") translate([1.1, 2.2, 1.0]) cube([70.0, 100.4, DRIVE_H]);
    }
    translate([12.5, 4.0, 18.0 + BAY_PITCH]) {
        color("#64748b") stacked_sled();
        color("#94a3b8") translate([1.1, 2.2, 1.0]) cube([70.0, 100.4, DRIVE_H]);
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
    color("#23262A") barrel();
    color("#23262A") magnetic_lid();
    color("#1e2226") base_plate();
    internal_hardware(0);
} else if (PART == "cutaway") {
    color("#23262A") difference() {
        barrel();
        translate([-2, -2, DECK_Z - 1]) cube([86, 86, 35]);
    }
    color("#1e2226") base_plate();
    internal_hardware(36.0);
}
