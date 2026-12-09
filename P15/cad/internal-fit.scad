use <../../shared/cad/board-mounts.scad>
use <ssd-service.scad>
// Millimetres. KiCad (x,y) -> assembly (37+x,222-y).
use <../../shared/cad/DATUM_v44_common.scad>

module p15_board_profile() {
    polygon([[55,0],[219,0],[219,54],[221,56],[274,56],[274,114],
             [0,114],[0,56],[53,56],[55,54]]);
}

// Plug location follows the CS-MSZ160NB front photograph, scaled in XY only.
// The saved rectangular pack gauge still includes the ears and lead root.
module p15_battery_interface(rear) {
    color("#e0c476") translate([204,rear+.20,4.55])
        cube([24,110.5-rear-.20,2.7]);
    color("#8f8a76") translate([203.5,109,4.2]) cube([25,8,3.25]);
}

module p15_internal_fit(part="all") {
    // CS-MSZ160NB (BTY-M54), nominal retail envelope, mm. Long edge with lead aft.
    pack_w=11.61*25.4+0.127;
    pack_d=4.01*25.4+0.127;
    pack_t=0.26*25.4;
    pack_y=4;
    rear=pack_y+pack_d;
    // Inspection only: battery lead and RF harness corridors; CAD solids reserve free space.
    // Trial keyboard extends to the pocket floor (Z=10), with 0.30 below
    // for assembly/deflection. Its actual flange and fasteners are unmeasured.
    if (part=="keyboard_allowance")
        translate([14,106,9.70]) cube([320,106,2.3]);
    if (part=="wire_space" || part=="battery_interface") p15_battery_interface(rear);
    if (part=="wire_space") {
        translate([250,211,5.9]) cube([4.5,17,1.2]);
    }
    if (part=="all" || part=="pack" || part=="pack_gauge")
        color([0.12,0.15,0.20]) translate([(348-pack_w)/2,pack_y,1.4])
            cube([pack_w,pack_d,part=="pack_gauge" ? (pack_t+.127)*1.10+.20 : pack_t]);
    // Side and rear location stops. The centre of the rear edge remains free for the lead.
    if (part=="all" || part=="guides") {
        for(x=[25.0,322.1]) translate([x,27,1]) cube([.9,47,2.0]);
        // Rear edge is recessed between the two tabs visible on the stock pack.
        // Locate behind the tabs in X; actual tab Z and restraint loads await samples.
        for(x=[37.5,299.0]) translate([x,106.7,1]) cube([13,1,2.0]);
    }
    if (part=="all" || part=="board")
        color([0.08,0.27,0.18]) difference() {
            translate([37,222,3]) mirror([0,1,0])
            linear_extrude(1.2) p15_board_profile();
            board_drills("P15");
            ssd_drills();
        }
    if (part=="all" || part=="ssds")
        p15_storage();
    if (part=="all" || part=="ssd_power")
        ssd_power_parts();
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
