// DATUM P15 enclosure / industrial design study 02. Units in mm.
// SHOW_CONTEXT adds visual stand-ins for purchased assemblies.
// Set PRIVACY_ON = false to inspect the other stop.
SHOW_CONTEXT = true;
SHOW_LID = true;
PRIVACY_ON = true;
LID_OPEN_ANGLE = 105;
W = 348; D = 238; H_BASE = 12.2; H_LID = 5.6;
WALL = 1.8; R_CORNER = 4;
KB_W = 292; KB_D = 106; KB_Y = 106;
TP_W = 130; TP_D = 82; TP_Y = 14;
SW_W = 26; SW_D = 7.2;
SW_X = W-46; SW_Y = D-19-SW_D/2;
SW_GAP = 0.25; SW_TRAVEL = 3.2;
CAP_W = SW_W-2*SW_GAP-SW_TRAVEL; CAP_D = SW_D-2*SW_GAP;
PIVOT_Y = D-3.0; PIVOT_Z = H_BASE+0.45;
LID_D = PIVOT_Y-3.35;
HINGE_LEN = 32; HINGE_R = 2.8;
HINGE_X = [48, W-48-HINGE_LEN];
$fn = 40;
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


        translate([SW_X,SW_Y,H_BASE-1.45])
            rounded_rect(SW_W, SW_D, 2.0, 1.3);
        for (x = HINGE_X)
            axial_barrel(x-0.30, HINGE_LEN+0.6, HINGE_R+0.85);
        port_cutouts();
        d_shell_screw_holes();
        bottom_intake_vents();
    }
}

module privacy_track() {
    translate([SW_X+0.08,SW_Y+0.08,H_BASE-1.45])
        rounded_rect(SW_W-0.16, SW_D-0.16, 0.90, 1.22);
}
module signal_inlay() {
    // Right-hand inlay is fully behind the cap at the non-private stop.
    translate([SW_X+SW_W-3.55, SW_Y+0.85,H_BASE-0.54])
        rounded_rect(2.85, SW_D-1.7, 0.17, 0.56);
}
module privacy_cap() {
    translate([SW_X+SW_GAP+(PRIVACY_ON ? 0 : SW_TRAVEL),
               SW_Y+SW_GAP, H_BASE]) difference() {
        // A narrow edge bevel catches light even when the cap is low.
        hull() {
            translate([0,0,-0.32]) rounded_rect(CAP_W,CAP_D,0.43,0.98);
            translate([0.24,0.24,0.33])
                rounded_rect(CAP_W-0.48,CAP_D-0.48,0.02,0.77);
        }
        for (i = [-2:2])
            translate([CAP_W*0.50+i*1.45, 1.15, 0.13])
                rounded_rect(0.43,CAP_D-2.3,0.50,0.20);
    }
}

module axial_barrel(x, length, radius) {
    translate([x,PIVOT_Y,PIVOT_Z]) rotate([0,90,0])
        cylinder(r=radius,h=length,$fn=64);
}
module fixed_hinge_ends() {
    for (x=HINGE_X) for (offset=[0,HINGE_LEN-3.4]) {
        axial_barrel(x+offset,3.4,HINGE_R);
        // Ends key into the base, independently of the rotating sleeve.
        translate([x+offset,PIVOT_Y-1.8,H_BASE-3.8])
            cube([3.4,3.6,3.95]);
    }
}
module moving_sleeves() {
    for (x=HINGE_X)
        axial_barrel(x+3.78,HINGE_LEN-7.56,HINGE_R);
}
module lid_pose() {
    translate([0,PIVOT_Y,PIVOT_Z]) rotate([-LID_OPEN_ANGLE,0,0])
        translate([0,-PIVOT_Y,0]) children();
}
module display_lid() {
    difference() {
        rounded_rect(W,LID_D,H_LID,R_CORNER);
        translate([5.5,8.5,-0.5]) cube([W-11,D-22.5,2.2]);
        for (x=HINGE_X)
            translate([x-0.35,PIVOT_Y-3.4,-0.1])
                cube([HINGE_LEN+0.7,7,H_LID+0.2]);
    }
    for (x=HINGE_X)
        translate([x+4.2,PIVOT_Y-5.2,0.25])
            rounded_rect(HINGE_LEN-8.4,5.2,1.65,0.6);
}

// Context inserts illustrate scale and appearance; these are not vendor parts.
module glass() {
    translate([5.8,8.8,0.45]) rounded_rect(W-11.6,D-23.1,1.2,1.15);
}
module touch_surface() {
    translate([(W-TP_W)/2+0.45,TP_Y+0.45,H_BASE-1.18])
        rounded_rect(TP_W-0.9,TP_D-0.9,1.05,1.6);
}
module key_tray() {
    translate([(W-KB_W)/2+0.2,KB_Y+0.2,H_BASE-2.1])
        rounded_rect(KB_W-0.4,KB_D-0.4,0.85,1.8);
}
// x, y, cap width, cap depth, legend
KEYS = [
    [31, 199.5, 21.733, 10.1, "Esc"],
    [54.833, 199.5, 17.761, 10.1, "F1"],
    [74.694, 199.5, 17.761, 10.1, "F2"],
    [94.556, 199.5, 17.761, 10.1, "F3"],
    [114.417, 199.5, 17.761, 10.1, "F4"],
    [134.278, 199.5, 17.761, 10.1, "F5"],
    [154.139, 199.5, 17.761, 10.1, "F6"],
    [174.0, 199.5, 17.761, 10.1, "F7"],
    [193.861, 199.5, 17.761, 10.1, "F8"],
    [213.722, 199.5, 17.761, 10.1, "F9"],
    [233.583, 199.5, 17.761, 10.1, "F10"],
    [253.444, 199.5, 17.761, 10.1, "F11"],
    [273.306, 199.5, 17.761, 10.1, "F12"],
    [293.167, 199.5, 21.733, 10.1, "Del"],
    [31, 182, 16.967, 15.3, "`"],
    [50.067, 182, 16.967, 15.3, "1"],
    [69.133, 182, 16.967, 15.3, "2"],
    [88.2, 182, 16.967, 15.3, "3"],
    [107.267, 182, 16.967, 15.3, "4"],
    [126.333, 182, 16.967, 15.3, "5"],
    [145.4, 182, 16.967, 15.3, "6"],
    [164.467, 182, 16.967, 15.3, "7"],
    [183.533, 182, 16.967, 15.3, "8"],
    [202.6, 182, 16.967, 15.3, "9"],
    [221.667, 182, 16.967, 15.3, "0"],
    [240.733, 182, 16.967, 15.3, "-"],
    [259.8, 182, 16.967, 15.3, "="],
    [278.867, 182, 36.033, 15.3, "Backspace"],
    [31, 164, 26.5, 15.3, "Tab"],
    [59.6, 164, 16.967, 15.3, "Q"],
    [78.667, 164, 16.967, 15.3, "W"],
    [97.733, 164, 16.967, 15.3, "E"],
    [116.8, 164, 16.967, 15.3, "R"],
    [135.867, 164, 16.967, 15.3, "T"],
    [154.933, 164, 16.967, 15.3, "Y"],
    [174.0, 164, 16.967, 15.3, "U"],
    [193.067, 164, 16.967, 15.3, "I"],
    [212.133, 164, 16.967, 15.3, "O"],
    [231.2, 164, 16.967, 15.3, "P"],
    [250.267, 164, 16.967, 15.3, "["],
    [269.333, 164, 16.967, 15.3, "]"],
    [288.4, 164, 26.5, 15.3, "\\"],
    [31, 146, 31.267, 15.3, "Caps"],
    [64.367, 146, 16.967, 15.3, "A"],
    [83.433, 146, 16.967, 15.3, "S"],
    [102.5, 146, 16.967, 15.3, "D"],
    [121.567, 146, 16.967, 15.3, "F"],
    [140.633, 146, 16.967, 15.3, "G"],
    [159.7, 146, 16.967, 15.3, "H"],
    [178.767, 146, 16.967, 15.3, "J"],
    [197.833, 146, 16.967, 15.3, "K"],
    [216.9, 146, 16.967, 15.3, "L"],
    [235.967, 146, 16.967, 15.3, ";"],
    [255.033, 146, 16.967, 15.3, "'"],
    [274.1, 146, 40.8, 15.3, "Enter"],
    [31, 128, 40.8, 15.3, "Shift"],
    [73.9, 128, 16.967, 15.3, "Z"],
    [92.967, 128, 16.967, 15.3, "X"],
    [112.033, 128, 16.967, 15.3, "C"],
    [131.1, 128, 16.967, 15.3, "V"],
    [150.167, 128, 16.967, 15.3, "B"],
    [169.233, 128, 16.967, 15.3, "N"],
    [188.3, 128, 16.967, 15.3, "M"],
    [207.367, 128, 16.967, 15.3, ","],
    [226.433, 128, 16.967, 15.3, "."],
    [245.5, 128, 16.967, 15.3, "/"],
    [264.567, 128, 26.5, 15.3, "↑"],
    [293.167, 128, 21.733, 15.3, "End"],
    [31, 110, 20.78, 15.3, "Ctrl"],
    [53.88, 110, 16.967, 15.3, "Fn"],
    [72.947, 110, 21.733, 15.3, "Super"],
    [96.78, 110, 19.827, 15.3, "Alt"],
    [118.707, 110, 94.187, 15.3, ""],
    [214.993, 110, 18.873, 15.3, "Alt"],
    [235.967, 110, 21.733, 15.3, "Ctrl"],
    [259.8, 110, 16.967, 15.3, "←"],
    [278.867, 110, 16.967, 15.3, "↓"],
    [297.933, 110, 16.967, 15.3, "→"]
];

module keycaps() {
    for (k=KEYS) translate([k[0],k[1],H_BASE-1.23])
        hull() {
            rounded_rect(k[2],k[3],0.16,1.45);
            translate([0.58,0.58,1.48])
                rounded_rect(k[2]-1.16,k[3]-1.16,0.06,1.1);
        }
}

color([0.27,0.29,0.31]) base_chassis();
color([0.09,0.10,0.11]) privacy_track();
color([0.85,0.32,0.12]) signal_inlay();
color([0.23,0.24,0.25]) privacy_cap();
color([0.25,0.26,0.27]) fixed_hinge_ends();
color([0.29,0.30,0.31]) moving_sleeves();
if (SHOW_LID) lid_pose() {
    color([0.15,0.16,0.17]) display_lid();
    if (SHOW_CONTEXT) color([0.06,0.07,0.08]) glass();
}
if (SHOW_CONTEXT) {
    color([0.22,0.23,0.24]) touch_surface();
    color([0.09,0.10,0.11]) key_tray();
    color([0.14,0.15,0.16]) keycaps();
}
