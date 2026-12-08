// Millimetres in the assembly frame. Solid envelopes include component packaging.
use <../../shared/cad/DATUM_v44_common.scad>

module a14_internal_fit(part="all") {
    // Inspection only: battery lead and RF harness corridors; CAD solids reserve free space.
    if (part=="wire_space") {
        translate([149,118,3.2]) cube([10,10,1.0]);
        translate([201,202,3.55]) cube([8,7,1.3]);
    }
    if (part=="all" || part=="pack")
        color([0.12,0.15,0.20]) translate([27,6,0.95]) rounded_rect(254,112,3.85,2);
    if (part=="all" || part=="guides")
        color([0.22,0.23,0.25]) {
            for (x=[25.4,281.6]) translate([x,20,0.75]) cube([1,84,2.2]);
            for (x=[48,244], y=[4.2,118.8]) translate([x,y,0.75]) cube([16,1,2.2]);
        }
    if (part=="all" || part=="backer")
        color([0.38,0.40,0.42]) translate([88,4,5.45]) rounded_rect(132,83,0.30,2);
    if (part=="all" || part=="board")
        color([0.08,0.27,0.18]) translate([30,120,1.95]) rounded_rect(248,82,0.80,1.5);
    if (part=="all" || part=="ssd")
        color([0.18,0.24,0.18]) translate([52,125,3.35]) cube([80,22,2.2]);
    if (part=="all" || part=="wifi")
        color([0.34,0.35,0.32]) translate([194,180,3.35]) cube([30,22,2.2]);
    if (part=="all" || part=="soc")
        color([0.22,0.22,0.22]) translate([124,154,2.75]) cube([24,24,1.65]);
    if (part=="all" || part=="tim")
        color([0.54,0.57,0.60]) translate([124,154,4.4]) cube([24,24,0.20]);
    if (part=="all" || part=="spreader")
        color([0.72,0.45,0.20]) union() {
            translate([42,148,4.60]) rounded_rect(224,31,1,2);
            for (x=[54,232]) translate([x,178,4.60]) cube([22,27,1]);
        }
    if (part=="all" || part=="contacts")
        color([0.54,0.57,0.60]) for (x=[54,232]) translate([x,199,5.60]) cube([22,6,0.15]);
    if (part=="all" || part=="speakers")
        color([0.28,0.30,0.34]) for (x=[4,284]) translate([x,16,1.1]) rounded_rect(19,76,4.4,2);
}
