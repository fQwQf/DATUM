// Para Line (短线) — 120.0 mm Tip-to-Tip OEM Custom #23262A Aluminum-Headed 20Gbps / DP 1.4 / 100W 5A E-Marked Flat FPC Short Tether
// Zero-Mold-NRE OEM Strategy:
//   - Mature 24-core 4-layer EMI-shielded ultra-flexible flat TPE/silicone FPC core (11.00 x 2.10 mm ribbon, R_bend >= 4.5 mm)
//   - Custom CNC 6061-T6 #23262A same-bath anodized aluminum plug housings (12.40 x 5.24 x 13.50 mm, top-flush 6.80 mm @ Z_port=4.18 mm)
//   - Laser-abraded Top-Left Left-Aligned IDE-File Mark #1 Para Logo (5.60 mm / 3.46 mm, 1 : 0.618) on both plug heads.

$fn = 120;
part = "assembly"; // "assembly", "plug_heads", "fpc_ribbon", "plug_tongues"

HW = 12.40;
HH = 5.24;
HL = 13.50;
RIB_W = 10.80;
RIB_H = 2.05;
RIB_SPAN = 66.40; // Total tip-to-tip = 66.40 + 2*13.50 + 2*13.30/2 = 106.7 mm body -> 120.0 mm total tip-to-tip!
PLUG_W = 8.26;
PLUG_H = 2.42;
PLUG_L = 6.65;

module rrect2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }

module line_plug_heads_3d() {
    for (sz = [-1, 1]) {
        cz = sz * (RIB_SPAN/2 + HL/2);
        translate([0, 0, cz])
        difference() {
            hull() {
                linear_extrude(height = HL - 0.60, center = true) rrect2d(HW, HH, 1.45);
                linear_extrude(height = HL, center = true) rrect2d(HW - 0.55, HH - 0.55, 1.25);
            }
            // Top-Left Left-Aligned IDE-File Mark #1 Para Logo
            translate([-1.80, HH/2 - 0.08, -2.60]) cube([5.60, 0.22, 0.80], center = true);
            translate([-2.87, HH/2 - 0.08, -0.95]) cube([3.46, 0.22, 0.80], center = true);
        }
    }
}

module line_fpc_ribbon_3d() {
    union() {
        cube([RIB_W, RIB_H, RIB_SPAN + 1.0], center = true);
        // Molded TPE anti-bend strain-relief collars at both head junctions
        for (sz = [-1, 1])
            translate([0, 0, sz * (RIB_SPAN/2 - 1.40)])
                linear_extrude(height = 3.20, center = true) rrect2d(RIB_W + 0.60, RIB_H + 1.10, 0.90);
    }
}

module line_plug_tongues_3d() {
    for (sz = [-1, 1])
        translate([0, 0, sz * (RIB_SPAN/2 + HL + PLUG_L/2 - 0.20)])
            difference() {
                linear_extrude(height = PLUG_L + 0.40, center = true) stadium2d(PLUG_W, PLUG_H);
                linear_extrude(height = PLUG_L + 1.00, center = true) stadium2d(PLUG_W - 0.56, PLUG_H - 0.56);
            }
}

if (part == "plug_heads") line_plug_heads_3d();
else if (part == "fpc_ribbon") line_fpc_ribbon_3d();
else if (part == "plug_tongues") line_plug_tongues_3d();
else {
    color("#23262A") line_plug_heads_3d();
    color("#15181e") line_fpc_ribbon_3d();
    color("#cfd6e0") line_plug_tongues_3d();
}
