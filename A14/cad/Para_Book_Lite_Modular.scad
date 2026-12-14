// Para Book Lite (A14 v1.1) — 308 x 218 mm Micro-Wedge Fanless Modular 14.0" 3:2 ARM Laptop
// Principle: 2.5-3.0mm Thin-Plate Shallow CNC -> Stamping Ready | 6x Captive Torx T5 Single-Tool Bottom Access
// Modular Architecture: 62x45x0.8mm Inverted RK3588 Compute Subcard + 1.0mm Vapor Chamber + 4L Perimeter Host + L/R Quick-Swap USB-C + Zero-Glue Screw-Tab Battery

PART = "assembly"; // [assembly, upper_deck, bottom_pan, lid, vc_plate, service_view]
$fn = 48;

W = 308.0;
D = 218.0;
H_BASE = 8.2;
H_LID = 3.6;
R = 3.2;

module rrect(w, d, h, r) {
    linear_extrude(h)
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r);
}

module upper_deck() {
    difference() {
        // Shallow-pocket 6061-T6 / Stamping-ready C-deck unibody (Z = 1.6..8.2 mm)
        translate([0, 0, 1.6]) rrect(W, D, H_BASE - 1.6, R);
        // Main internal cavity open downward for 100% single-side bottom serviceability!
        translate([2.2, 2.2, 1.4]) rrect(W - 4.4, D - 4.4, H_BASE - 2.8, 2.0);
        // Keyboard recess (292 x 104 mm) & glass trackpad recess (128 x 78 mm) on top face
        translate([8.0, 96.0, H_BASE - 1.7]) rrect(292.0, 104.0, 2.0, 1.5);
        translate([90.0, 10.0, H_BASE - 1.1]) rrect(128.0, 78.0, 1.5, 1.5);
        // Concealed drop-hinge & non-metallic Wi-Fi 7 FPC antenna trough at rear
        translate([28.0, D - 9.0, H_BASE - 3.6]) rrect(W - 56.0, 9.5, 4.0, 1.2);
        // Left & Right Quick-Swap USB-C Service Port Apertures
        translate([-0.5, 168.0, 3.2]) cube([4.0, 10.0, 3.6]);
        translate([W - 3.5, 168.0, 3.2]) cube([4.0, 10.0, 3.6]);
    }
}

module bottom_pan() {
    // 1.6 mm thin flat 6061-T6 service bottom cover secured by ONLY 6 captive Torx T5 screws!
    difference() {
        hull() {
            translate([3.0, 3.0, 0]) rrect(W - 6.0, D - 6.0, 0.2, 2.0);
            translate([0, 0, 1.5]) rrect(W, D, 0.1, R);
        }
        for (px = [14.0, W/2, W - 14.0], py = [12.0, D - 12.0])
            translate([px, py, -0.2]) cylinder(d = 2.4, h = 2.5);
    }
}

module display_lid() {
    difference() {
        rrect(W, D, H_LID, R);
        // 14.0" 3:2 IPS 60/90Hz panel pocket
        translate([4.5, 12.0, -0.2]) rrect(W - 9.0, D - 18.0, 2.3, 1.2);
        // Mark #1 CNC 0.2mm dual-groove datum on outer A-cover
        translate([18.0, D - 22.0, H_LID - 0.25]) cube([18.0, 2.2, 0.5]);
        translate([18.0, D - 27.2, H_LID - 0.25]) cube([11.1, 2.2, 0.5]);
    }
}

module vc_plate() {
    // 1.0 mm Copper Vapor Chamber coupling inverted RK3588 die directly to aluminum chassis
    difference() {
        rrect(136.0, 52.0, 1.0, 2.0);
        for (x = [4, 132], y = [4, 48]) translate([x, y, -0.2]) cylinder(d = 2.3, h = 1.5);
    }
}

module modular_internals() {
    // 1. 4-Layer Cheap Perimeter Host Short Board (220 x 60 x 1.0 mm)
    color("#15803d") difference() {
        translate([44.0, 144.0, 3.4]) cube([220.0, 60.0, 1.0]);
        translate([118.0, 149.0, 3.2]) cube([64.0, 46.0, 1.5]);
    }
    // 2. Detachable 62 x 45 x 0.8 mm Inverted RK3588 Compute Subcard (4x M2x4 screws)
    color("#0284c7") translate([119.0, 150.0, 4.0]) cube([62.0, 45.0, 0.8]);
    // 3. Left & Right Quick-Swap 28 x 16 mm 2L USB-C Service Cards (2x M2x4 screws each!)
    color("#0d9488") translate([3.0, 159.0, 3.4]) cube([28.0, 16.0, 1.2]);
    color("#0d9488") translate([W - 31.0, 159.0, 3.4]) cube([28.0, 16.0, 1.2]);
    // 4. Single-Sided Tool-Free M.2 2280 NVMe + Hinge-Side M.2 2230 Wi-Fi 7
    color("#2563eb") translate([50.0, 152.0, 2.0]) cube([62.0, 22.0, 1.4]);
    color("#7c3aed") translate([192.0, 180.0, 2.2]) cube([22.0, 22.0, 1.2]);
    // 5. Zero-Glue Mechanical-Tab Quick-Release Rectangular Battery (248 x 122 x 4.8 mm, 55.4-72 Wh)
    color("#334155") translate([30.0, 12.0, 1.8]) rrect(248.0, 122.0, 4.8, 2.0);
    // Mechanical screw ears (zero adhesive!)
    for (ex = [24.0, 278.0], ey = [30.0, 110.0])
        color("#eab308") translate([ex, ey, 2.4]) cube([6.0, 8.0, 1.4]);
}

if (PART == "upper_deck") upper_deck();
else if (PART == "bottom_pan") bottom_pan();
else if (PART == "lid") display_lid();
else if (PART == "vc_plate") vc_plate();
else if (PART == "assembly") {
    color("#282c32") upper_deck();
    color("#22262b") bottom_pan();
    translate([0, D - 2.0, H_BASE + 0.6]) rotate([-105, 0, 0]) translate([0, -(D - 2.0), 0])
        color("#2c3138") display_lid();
} else if (PART == "service_view") {
    // Inverted bottom-up technician view with 6-screw bottom pan removed -> 100% single-face access!
    color("#282c32") upper_deck();
    modular_internals();
    color("#b45309") translate([100.0, 146.0, 1.9]) cube([108.0, 48.0, 0.9]); // 1.0mm Copper VC lifted/visible
}
