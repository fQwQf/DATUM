// Millimetres. KiCad (x,y) -> assembly (37+x,222-y).
use <../../shared/cad/DATUM_v44_common.scad>

module p15_board_profile() {
    polygon([[55,0],[219,0],[219,54],[221,56],[274,56],[274,114],
             [0,114],[0,56],[53,56],[55,54]]);
}

module p15_internal_fit(part="all") {
    // Inspection only: battery lead and RF harness corridors; CAD solids reserve free space.
    if (part=="wire_space") {
        translate([168,98,4.85]) cube([12,20,1.5]);
        translate([250,211,5.9]) cube([4.5,17,1.2]);
    }
    if (part=="all" || part=="pack")
        color([0.12,0.15,0.20]) translate([27,10,1.4]) rounded_rect(294,88,6.2,2.5);
    if (part=="all" || part=="board")
        color([0.08,0.27,0.18]) translate([37,222,3]) mirror([0,1,0])
            linear_extrude(1.2) p15_board_profile();
    if (part=="all" || part=="ssds")
        color([0.18,0.24,0.18]) for (x=[95,231]) translate([x,114,5.65]) cube([22,80,2.2]);
    if (part=="all" || part=="ram")
        color([0.17,0.31,0.20]) translate([135,127,4.2]) cube([78,34,4.6]);
    if (part=="all" || part=="wifi")
        color([0.34,0.35,0.32]) translate([220,197,5.65]) cube([30,22,2.2]);
    // The rectangles reserve complete blower housings, including their scrolls.
    if (part=="all" || part=="blowers")
        color([0.18,0.20,0.22]) for (x=[39,259]) translate([x,169,1.6]) rounded_rect(50,50,5.8,2);
    if (part=="all" || part=="fins")
        color([0.63,0.43,0.27]) for (x=[42,262]) translate([x,219,1.6]) cube([44,7,6.2]);
    if (part=="all" || part=="soc")
        color([0.20,0.21,0.22]) translate([162,168,4.2]) cube([24,24,2.2]);
    if (part=="all" || part=="tim")
        color([0.54,0.57,0.60]) translate([162,168,6.4]) cube([24,24,0.2]);
    if (part=="all" || part=="cooler")
        color([0.72,0.45,0.20]) union() {
            translate([162,168,6.6]) cube([24,24,1.2]);
            translate([162,168,7.8]) cube([24,24,1.2]);
            translate([168,190,7.8]) cube([12,33,1.2]);
            translate([54,220,7.8]) cube([240,5,1.2]);
        }
    if (part=="all" || part=="speakers")
        color([0.28,0.30,0.34]) for (x=[4,325]) translate([x,16,1.6]) rounded_rect(19,76,5.8,2);
}
