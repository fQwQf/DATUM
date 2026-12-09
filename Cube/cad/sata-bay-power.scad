// Bottom of 1.6 mm FR-4 is the local Z datum. Flip the KiCad Y axis into case Y.
module bay_mount_xy() {
    for(p=[[3.5,3.5],[49,12],[3.5,20.5]]) translate([p.x,-p.y,0]) children();
}
module bay_lace_xy() {
    for(p=[[39.2,2.7],[49.3,2.7],[39.6,21.45],[49.3,21.45]])
        translate([p.x,-p.y,0]) children();
}
module bay_standoffs() {
    bay_mount_xy() difference() {
        translate([0,0,-4.1]) cylinder(d=5.0,h=4.1);
        translate([0,0,-3.55]) cylinder(d=1.65,h=3.6);
    }
}
module bay_fasteners() {
    bay_mount_xy() {
        // M2 x 4 mm; show threaded engagement with the pilot-diameter core.
        translate([0,0,-2.4]) cylinder(d=1.60,h=4);
        translate([0,0,1.6]) cylinder(d=3.8,h=1.55);
    }
}
module bay_pcb() {
    difference() {
        translate([0,-24,0]) cube([52,24,1.6]);
        bay_mount_xy() translate([0,0,-.1]) cylinder(d=2.2,h=1.8);
        bay_lace_xy() translate([0,0,-.1]) cylinder(d=2.8,h=1.8);
        for(p=[[42,6.2,1.25],[46.8,6.2,1.25],[42,17.8,.90],[46.6,17.8,.90]])
            translate([p.x,-p.y,-.1]) cylinder(d=p.z,h=1.8);
    }
}
module bay_components() {
    // Populated top outlines include solder/placement allowance; height in mm.
    for(p=[[24,12,4.2,3.2,.9],[36.15,19.4,3.1,5.3,2.7],
           [33,19,1.9,3.5,1.9],[33,5.1,1.1,1.9,1.05],
           [24.575,6.4,1.9,1.1,.85],[22.925,4.15,1.9,1.1,.85],
           [20.4,7,1.9,1.1,.85],[16.8,6.4,1.9,1.1,.85],
           [17.6,9.4,1.9,1.1,.85],[17,14.1,1.9,1.1,.85],
           [18,17,1.9,1.1,.85],[29.55,20.3,1.1,1.9,.85],[17.2,11.75,1.9,1.1,1.05]])
        translate([p.x-p[2]/2,-p.y-p[3]/2,1.6]) cube([p[2],p[3],p[4]]);
}
module bay_lead_keepouts() {
    // Installed wire pairs lie flat on top. These are local escape envelopes only.
    for(p=[[42,6.2,1.15,1],[46.8,6.2,1.15,1],[42,17.8,1.05,-1],[46.6,17.8,1.05,-1]]) {
        y0=-p.y; y1=p[3]>0 ? 1.8 : -26.8;
        translate([p.x-p.z,min(y0,y1),1.6]) cube([2*p.z,abs(y1-y0),2*p.z]);
    }
    for(p=[[39.2,49.3,2.7],[39.6,49.3,21.45]]) {
        // Separate envelope for flat lacing on top and its knot below the board.
        translate([p.x,-p.z-1,3.7]) cube([p.y-p.x,2,.8]);
        translate([p.x-1,-p.z-1.35,-3.2]) cube([2,2.7,3.2]);
    }
}
