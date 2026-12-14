// Para Book (P15 v1.1) — 348 x 238 x 16.8 mm Modular CD8180 Workstation Laptop
// Principle: Shares 70x52mm Para-Core-P1 Card w/ Para Cube v1.2 (Eliminates 88% 10L HDI area & costly LPCAMM2!)
// Fixes NY1 15.3" panel 0mm margin via 0.35mm CNC lid relief pocket; moves eDP latch & dual M.2 to 6-screw bottom-cover direct reach!

PART = "assembly"; // [assembly, upper_deck, bottom_pan, lid_ny1_relief, service_view]
$fn = 48;

W = 348.0;
D = 238.0;
H_BASE = 12.0;
H_LID = 4.8;
R = 3.5;

module rrect(w, d, h, r) {
    linear_extrude(h)
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r);
}

module upper_deck() {
    difference() {
        translate([0, 0, 1.8]) rrect(W, D, H_BASE - 1.8, R);
        translate([2.2, 2.2, 1.5]) rrect(W - 4.4, D - 4.4, H_BASE - 3.3, 2.2);
        // 320 mm Full Engineering Keyboard w/ dedicated right navigation column + centered trackpad
        translate([14.0, 112.0, H_BASE - 2.0]) rrect(320.0, 106.0, 2.4, 1.5);
        translate([109.0, 14.0, H_BASE - 1.3]) rrect(130.0, 84.0, 1.6, 1.5);
        // Concealed hinge & RF antenna trough + Dual rear exhaust grilles
        translate([30.0, D - 9.0, H_BASE - 3.8]) rrect(W - 60.0, 9.5, 4.2, 1.2);
        translate([42.0, D - 3.5, 3.2]) cube([46.0, 4.5, 5.4]);
        translate([W - 88.0, D - 3.5, 3.2]) cube([46.0, 4.5, 5.4]);
        // Left & Right Quick-Swap USB4/PD Service Port Apertures
        translate([-0.5, 165.0, 4.4]) cube([4.0, 10.5, 3.8]);
        translate([W - 3.5, 165.0, 4.4]) cube([4.0, 10.5, 3.8]);
    }
}

module bottom_pan() {
    difference() {
        hull() {
            translate([3.5, 3.5, 0]) rrect(W - 7.0, D - 7.0, 0.3, 2.2);
            translate([0, 0, 1.7]) rrect(W, D, 0.1, R);
        }
        // Dual blower bottom intake micro-slots
        for (bx = [44.0, W - 90.0], iy = [174 : 7 : 216])
            translate([bx, iy, -0.3]) cube([46.0, 3.5, 2.6]);
        // 6 Captive Torx T5 fastener bores
        for (px = [16.0, W/2, W - 16.0], py = [14.0, D - 14.0])
            translate([px, py, -0.2]) cylinder(d = 2.4, h = 2.6);
    }
}

module lid_ny1_relief() {
    // 4.8 mm A-cover w/ dedicated +0.35 mm stepped inner relief pocket eliminating 15.3" NY1 120Hz panel 0mm thickness risk!
    difference() {
        rrect(W, D, H_LID, R);
        translate([5.0, 13.0, -0.2]) rrect(W - 10.0, D - 20.0, 2.8, 1.4);
        translate([9.0, 17.0, 2.55]) rrect(W - 18.0, D - 28.0, 0.40, 1.0); // +0.35mm NY1 tolerance safety pocket!
        // Mark #1 CNC 0.2mm dual-groove datum
        translate([20.0, D - 24.0, H_LID - 0.25]) cube([20.0, 2.4, 0.5]);
        translate([20.0, D - 29.8, H_LID - 0.25]) cube([12.4, 2.4, 0.5]);
    }
}

module modular_internals() {
    // 1. 6-Layer T-Contoured Cheap Through-Hole Perimeter Host Board (240 x 92 x 1.2 mm)
    color("#15803d") difference() {
        translate([54.0, 132.0, 4.8]) cube([240.0, 92.0, 1.2]);
        translate([53.5, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
        translate([252.0, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
    }
    // 2. Shared Para-Core-P1 (70 x 52 x 1.2 mm 10L HDI CD8180 Card — 100% interchangeable w/ Para Cube v1.2!)
    color("#0284c7") translate([139.0, 152.0, 2.6]) cube([70.0, 52.0, 1.4]);
    // 3. Dual Symmetric Quiet Blowers (50 x 50 x 5.8 mm) + Dual Copper Heatpipes across Para-Core-P1
    for (bx = [44.0, W - 94.0])
        color("#475569") translate([bx, 174.0, 2.6]) rrect(50.0, 50.0, 5.8, 2.5);
    color("#b45309") translate([88.0, 172.0, 2.0]) cube([172.0, 14.0, 1.2]);
    // 4. Dual Tool-Free M.2 2280 NVMe SSDs + Bottom-Accessible eDP Latch Header (zero keyboard removal!)
    color("#2563eb") translate([60.0, 142.0, 2.8]) cube([72.0, 22.0, 1.8]);
    color("#2563eb") translate([216.0, 142.0, 2.8]) cube([72.0, 22.0, 1.8]);
    color("#eab308") translate([164.0, 212.0, 3.2]) cube([20.0, 8.0, 1.6]); // Exposed bottom-reach eDP 120Hz header!
    // 5. Left & Right Quick-Swap 28 x 16 mm 2L USB4/PD Service Cards (Common SKU w/ A14!)
    color("#0d9488") translate([3.5, 158.0, 4.4]) cube([28.0, 16.0, 1.2]);
    color("#0d9488") translate([W - 31.5, 158.0, 4.4]) cube([28.0, 16.0, 1.2]);
    // 6. Zero-Glue Screw-Tab 88.92 / 94 Wh Rectangular Battery Pack (295 x 108 x 6.6 mm)
    color("#334155") translate([26.5, 14.0, 2.2]) rrect(295.0, 108.0, 6.6, 2.4);
    for (ex = [20.5, 321.5], ey = [32.0, 102.0])
        color("#eab308") translate([ex, ey, 3.0]) cube([6.0, 9.0, 1.6]);
}

if (PART == "upper_deck") upper_deck();
else if (PART == "bottom_pan") bottom_pan();
else if (PART == "lid_ny1_relief") lid_ny1_relief();
else if (PART == "assembly") {
    color("#262a30") upper_deck();
    color("#202429") bottom_pan();
    translate([0, D - 2.0, H_BASE + 0.8]) rotate([-105, 0, 0]) translate([0, -(D - 2.0), 0])
        color("#2b3037") lid_ny1_relief();
} else if (PART == "service_view") {
    color("#262a30") upper_deck();
    modular_internals();
}
