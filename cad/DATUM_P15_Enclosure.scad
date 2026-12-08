// ============================================================================
// DATUM Series Unibody CNC Enclosure - Parametric OpenSCAD CAD Source (EVT-1)
// Models: DATUM P15 (15.6" 16:10 All-Around) & DATUM A14 (14.0" 3:2 Air)
// Units: millimeters (mm) | Coordinate Origin: Front-Left-Bottom of D-Shell
// ============================================================================

MODEL = "P15"; // Set to "P15" or "A14"
SHOW_LID = true;
LID_OPEN_ANGLE = 105; // Degrees (0 = closed, 180 = flat)

// --- Parametric Dimensions ---
W = (MODEL == "P15") ? 348.0 : 308.0;       // Width (X)
D = (MODEL == "P15") ? 238.0 : 218.0;       // Depth (Y)
H_BASE = (MODEL == "P15") ? 12.2 : 9.4;     // Base chassis height (Z)
H_LID  = (MODEL == "P15") ? 5.6  : 4.4;     // Display lid thickness (Z)
WALL   = 1.8;                               // CNC aluminum/Mg wall thickness
R_CORNER = 4.0;                             // Outer corner fillet radius

// Keyboard & Trackpad (No TrackPoint - maximized haptic glass area)
KB_W = (MODEL == "P15") ? 292.0 : 276.0;
KB_D = 106.0;
KB_Y = (MODEL == "P15") ? 106.0 : 94.0;
TP_W = (MODEL == "P15") ? 130.0 : 120.0;
TP_D = (MODEL == "P15") ? 82.0  : 74.0;
TP_Y = 14.0;

// Design Anchor: CNC Physical Privacy/Mode Toggle (Top-Right of C-Deck)
SW_W = 26.0;
SW_D = 10.0;
SW_X = W - 46.0;
SW_Y = D - 24.0;

// Exposed Chamfered Hinge Assembly
HINGE_W = (MODEL == "P15") ? 260.0 : 228.0;
HINGE_D = 11.0;

$fn = 36;

module rounded_rect(w, d, h, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=h);
        translate([w-r, r, 0]) cylinder(r=r, h=h);
        translate([r, d-r, 0]) cylinder(r=r, h=h);
        translate([w-r, d-r, 0]) cylinder(r=r, h=h);
    }
}

module port_cutouts() {
    z_mid = H_BASE * 0.52;
    if (MODEL == "P15") {
        // Left Side: 2x USB4, 1x Full HDMI 2.1, 1x USB-A
        for (y_pos = [196, 178]) {
            translate([-2, y_pos - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);
        }
        translate([-2, 154 - 7.5, z_mid - 2.5]) cube([8, 15.0, 5.0]); // HDMI 2.1
        translate([-2, 128 - 7.0, z_mid - 3.0]) cube([8, 14.0, 6.0]); // USB-A

        // Right Side: 1x USB4, 1x USB-A, 1x Full SD UHS-II, 1x 3.5mm Audio
        translate([W - 6, 196 - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);   // USB4
        translate([W - 6, 172 - 7.0, z_mid - 3.0]) cube([8, 14.0, 6.0]);  // USB-A
        translate([W - 6, 142 - 12.5, z_mid - 1.4]) cube([8, 25.0, 2.8]); // SD
        translate([W - 6, 114, z_mid]) rotate([0, 90, 0]) cylinder(d=4.2, h=8); // Audio
    } else {
        // A14 Minimalist Practical Ports: 1x USB4 Left, 1x USB4 + USB-A + Audio Right
        translate([-2, 182 - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);
        translate([W - 6, 182 - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);
        translate([W - 6, 156 - 7.0, z_mid - 3.0]) cube([8, 14.0, 6.0]);
        translate([W - 6, 130, z_mid]) rotate([0, 90, 0]) cylinder(d=4.2, h=8);
    }
}

module d_shell_screw_holes() {
    // 6x Captive Torx T5 standard service screws
    xs = [22.0, W/2.0, W - 22.0];
    ys = [16.0, D - 14.0];
    for (x = xs) for (y = ys) {
        translate([x, y, -0.5]) cylinder(d=3.6, h=2.5);
    }
}

module bottom_intake_vents() {
    // Rear thermal intake louver array
    for (x = [56 : 5.5 : W - 56]) {
        translate([x, D - 62, -0.5]) cube([2.6, 36.0, 3.0]);
    }
}

module base_chassis() {
    difference() {
        rounded_rect(W, D, H_BASE, R_CORNER);

        // Internal cavity for Mainboard (rear) + 88Wh Battery (front)
        translate([WALL, WALL, WALL])
            rounded_rect(W - 2*WALL, D - 2*WALL, H_BASE - WALL - 1.6, R_CORNER - 1.0);

        // C-Deck Keyboard Well (1.5mm+ travel scissor mechanism recess)
        translate([(W - KB_W)/2, KB_Y, H_BASE - 2.2])
            rounded_rect(KB_W, KB_D, 3.0, 2.0);

        // C-Deck Large Haptic Glass Trackpad Recess
        translate([(W - TP_W)/2, TP_Y, H_BASE - 1.2])
            rounded_rect(TP_W, TP_D, 2.0, 2.0);

        // Design Anchor: CNC Physical Privacy/Mode Toggle Recess
        translate([SW_X, SW_Y, H_BASE - 2.6])
            rounded_rect(SW_W, SW_D, 3.2, 2.5);

        // Rear Hinge Relief Cutout
        translate([(W - HINGE_W)/2 - 1.5, D - HINGE_D, H_BASE - 5.0])
            cube([HINGE_W + 3.0, HINGE_D + 2.0, 6.0]);

        port_cutouts();
        d_shell_screw_holes();
        bottom_intake_vents();
    }

    // Visual Signal-Orange Anodized Sub-plate inside Privacy Switch Cavity
    color([0.85, 0.32, 0.12])
        translate([SW_X + 1.5, SW_Y + 1.5, H_BASE - 2.2])
            rounded_rect(SW_W - 3.0, SW_D - 3.0, 0.8, 1.5);

    // Knurled CNC Metal Slider Knob (positioned left = Privacy Active)
    color([0.22, 0.24, 0.27])
        translate([SW_X + 2.0, SW_Y + 1.8, H_BASE - 1.4])
            rounded_rect(11.0, SW_D - 3.6, 2.0, 1.2);
}

module exposed_chamfered_hinge() {
    color([0.30, 0.33, 0.37])
    translate([(W - HINGE_W)/2, D - HINGE_D/2, H_BASE])
        rotate([0, 90, 0])
            cylinder(d=HINGE_D * 0.92, h=HINGE_W, $fn=8); // Octagonal chamfered profile
}

module display_lid() {
    // Logo-free matte A-shell with micro-bezel matte 16:10 / 3:2 display
    bezel_side = 5.5;
    bezel_top  = 8.5;
    bezel_bot  = 14.0;
    color([0.16, 0.18, 0.21])
    difference() {
        rounded_rect(W, D, H_LID, R_CORNER);
        // Display panel recess (B-side)
        translate([bezel_side, bezel_top, -0.5])
            cube([W - 2*bezel_side, D - bezel_top - bezel_bot, 2.2]);
    }
}

// --- Full Assembly ---
color([0.18, 0.20, 0.23]) base_chassis();
exposed_chamfered_hinge();

if (SHOW_LID) {
    translate([0, D - HINGE_D/2, H_BASE + 1.0])
        rotate([LID_OPEN_ANGLE, 0, 0])
            translate([0, -(D - HINGE_D/2), 0])
                display_lid();
}
