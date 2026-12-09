// World coordinates, mm. Rail trial in machined stainless, threads represented by tap drills.
// Component envelopes for a supported assembly with spring pressure against the upper lips.
function dock_mounts() = [[96,158],[102.9,191],[169.1,158],[169.1,191]];
function dock_contacts() = [[107.95,183.65],[107.95,190.4]];
module dock_drills() {
    for (p=dock_mounts()) translate([p[0],p[1],1.8]) cylinder(d=2.20,h=1.1,$fn=96);
}
module dock_springs() {
    for (p=dock_contacts())
        translate([p[0]-1.75,p[1]-2.90,2.75]) cube([3.5,5.8,1.70]);
}
module dock_rail_left(extended) {
    // x=105 is the left PCB edge. Thin lips engage its routed, solder-free rim.
    difference() {
        union() {
            translate([100.85,148.75,2.75]) cube([4.05,45.50,2.50]);
            if(extended) translate([93.90,155.9,2.75]) cube([9.3,4.2,2.50]);
            for (y=[156.4,189.4]) {
                translate([104.9,y,3.55]) cube([.48,3.20,.81]);
                translate([104.9,y,5.25]) cube([.48,3.20,.25]);
            }
            for (y=[148.40,194.14])
                translate([104.80,y,4.36]) cube([.80,.46,.89]);
        }
        // Clear the host's 3 mm power test pad and its external solder lead.
        translate([98.0,183.4,2.70]) cube([4.60,5.2,2.65]);
        for (p=[[extended ? 96 : 102.9,158],[102.9,191]])
            translate([p[0],p[1],2.70]) cylinder(d=1.60,h=2.70,$fn=48);
    }
}
module dock_rails() {
    dock_rail_left(true);
    translate([272,0,0]) mirror([1,0,0]) dock_rail_left(false);
}
module dock_screw_heads() {
    // Procurement envelope. A head larger than this must be rechecked against the pan.
    for (p=dock_mounts()) translate([p[0],p[1],1.15]) cylinder(d=4,h=.80,$fn=64);
}
