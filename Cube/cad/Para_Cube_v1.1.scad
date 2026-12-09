// Y=0 at the drawer openings. Bench-fit geometry in mm.
use <../../shared/cad/DATUM_v44_common.scad>
use <../../shared/cad/board-mounts.scad>
use <drawer-lock.scad>
use <sata-bay-power.scad>
PART="assembly"; // [assembly,shell,lid,sled,board,fan,headers,ssds,sata_space,latch,latch_released,drives,rails,pads,drive_limit,drive_gauge,rotor,keeper,locks,keepers,axles,keeper_screws,drawer_jig,bay_pcbs,bay_parts,bay_leads,bay_screws,bay_mounts,bay_power_jig]
LOCK_ANGLE=0; // [0:5:90]
DRIVE_H=15; // [7,9.5,15]
$fn=36;
centres=[40.6,115.4];
sled_width=72.15;
module rails() {
    for(cx=centres, side=[-1,1]) {
        translate([cx+side*32-2,2.3,6.45]) cube([4,117,8.5]);
        translate([cx+side*33.1-.80,116,14.85]) cube([1.6,2.0,.95]);
        for(y=[12,82]) {
            translate([cx+side*34.5-2.7,y,13.7]) cube([5.4,12,1.25]);
            translate([cx+side*36.825-.375,y,14.9]) cube([.75,12,.75]);
        }
    }
}
module pcb_ledges() {
    for(cx=[11,145],cy=[11,145]) difference(){
        translate([cx<78 ? 1.8 : cx-3,cy-3,32.0]) cube([12.2,6,4.7]);
        translate([cx,cy,32.75]) cylinder(d=1.60,h=4.1);
    }
}
module corners(){
    for(x=[4.1,151.9],y=[4.1,151.9]) translate([x,y,0]) children();
}
module lid_seats(){
    corners() difference(){
        translate([0,0,55]) cylinder(d=7.4,h=9);
        translate([0,0,61.9]) cylinder(d=5.15,h=2.2);
    }
}
module bay_locations(){
    for(cx=centres) translate([cx-26,149,10]) children();
}
module shell(){
    union(){
        translate([4,4,0]) rounded_rect(148,148,6,2.5);
        difference(){
            union(){
                hull(){ translate([4,4,6]) rounded_rect(148,148,.01,2.5);
                        translate([0,0,11]) rounded_rect(156,156,.01,4); }
                translate([0,0,11]) rounded_rect(156,156,49.5,4);
            }
            // Offset the inside along the bevel so the walls stay connected to the floor.
            hull(){ translate([6,6,6.5]) rounded_rect(144,144,.01,1.6);
                    translate([2.2,2.2,11]) rounded_rect(151.6,151.6,.01,2.5); }
            translate([2.2,2.2,11]) rounded_rect(151.6,151.6,49.7,2.5);
            translate([16,-1,46]) cube([10,5,3.5]);
            for(cx=centres) translate([cx-36.4,-1,14.5]) cube([72.8,105,17]);
            translate([14,152,39]) cube([128,6,15]);
        }
        for(cx=centres) translate([cx,.20,14.95]) keeper_seat();
        rails(); pcb_ledges(); lid_seats();
        bay_locations() bay_standoffs();
        // Hidden striker under the sill of the existing rear I/O aperture.
        translate([132.8,152.75,53.9]) cube([8.4,2.05,1.20]);
    }
}
module fan_points() {
    for(x=[25.5,130.5],y=[15.5,120.5]) translate([x,y,0]) children();
}
module lid(){
    difference(){
        union(){
            translate([0,0,64]) rounded_rect(156,156,2.5,4);
            hull(){ translate([0,0,66.5]) rounded_rect(156,156,.01,4);
                    translate([1.5,1.5,67.99]) rounded_rect(153,153,.01,2.5); }
            fan_points() translate([0,0,62]) cylinder(d=8,h=2.1);
        }
        translate([20,130,67.75]) cube([22,2.8,.5]);
        translate([20,123.4,67.75]) cube([13.6,2.8,.5]);
        corners() translate([0,0,63.95]) cylinder(d=5.15,h=2.15);
        for(x=[132.5,140.5]) translate([x,146.5,63.9]) cylinder(d=1.6,h=3.3);
        fan_points() translate([0,0,61.9]) cylinder(d=3.3,h=4.6);
    }
}
module fan(){
    difference(){
        translate([18,8,47]) rounded_rect(120,120,15,3);
        fan_points() translate([0,0,46.9]) cylinder(d=4.3,h=15.2);
    }
}
// Plugged header keepouts, including the removable housings. Cable bend checked separately on sample.
module headers(){
    translate([108,137.5,38.3]) cube([16.5,9,18]);
    translate([108,128.7,38.3]) cube([15.5,6.7,14]);
}
module board(){
    difference(){ translate([7,7,36.7]) cube([142,142,1.6]); board_drills("Cube"); }
}
// Drawer coordinates: Y=0 at its exposed face, connector-end datum at Y=116.60.
// Four pins engage the SIDE holes. They flex outward while the tray is outside the case.
pin_y=[116.60-90.60,116.60-14.00];
drive_floor=1.05;           // nominal assembled silicone stack
module side_pins(bores=false) {
    for(side=[-1,1], y=pin_y)
        translate([sled_width/2+side*35.30,y,drive_floor+3])
            rotate([0,-90*side,0])
                cylinder(h=bores ? 2.25 : 1.62,
                         d1=bores ? 2.45 : 1.6,d2=bores ? 2.45 : 1.2);
}
module sled(){
    difference(){
        union(){
            // Original visible face and two under-drive runners.
            cube([sled_width,1.65,6]);
            for(side=[-1,1]) {
                translate([sled_width/2+side*31-3,1.60,0]) cube([6,113.9,.80]);
                for(y=pin_y) {
                    // The beam is free along both edges; a short bridge fixes its root.
                    dir=y<50 ? 1 : -1;
                    translate([sled_width/2+side*33.5-2.5,y+dir*14-1.4,0])
                        cube([5,2.8,.85]);
                    translate([sled_width/2+side*35.48-.595,min(y,y+dir*14)-1.4,0])
                        cube([1.19,16.8,.85]);
                    translate([sled_width/2+side*35.66-.415,y-1.5,0])
                        cube([.83,3.0,5.20]);
                }
            }
            for(y=[15.0,53.0,112.2])
                translate([4,y,0]) cube([sled_width-8,3.3,.80]);
            translate([sled_width/2,0,0]) pivot_pedestal();
            side_pins();
        }
        // Adhesive-backed silicone is cut from stock sheet and seated in these pockets.
        for(side=[-1,1],y=pin_y)
            translate([sled_width/2+side*31-2.1,y-3.1,.65]) cube([4.2,6.2,.5]);
    }
}
module pads(){
    for(side=[-1,1],y=pin_y)
        translate([sled_width/2+side*31-2,y-3,.65]) cube([4,6,drive_floor-.65]);
}
module drive_body(limit=false) {
    width=limit ? 70.10 : 70.00;
    depth=limit ? 100.55 : 100.36;
    difference(){
        translate([(sled_width-width)/2,116.60-depth,drive_floor]) cube([width,depth,DRIVE_H]);
        side_pins(true);
    }
}
module in_drawers(){
    for(cx=centres) translate([cx-sled_width/2,.20,14.95]) children();
}
module drawers() { in_drawers() sled(); }
module drives() { in_drawers() drive_body(); }
if(PART=="bay_pcbs" || PART=="assembly") color("#255b4b") bay_locations() bay_pcb();
if(PART=="bay_parts" || PART=="assembly") color("#47494c") bay_locations() bay_components();
if(PART=="bay_screws" || PART=="assembly") color("#979a9d") bay_locations() bay_fasteners();
if(PART=="bay_leads") bay_locations() bay_lead_keepouts();
if(PART=="bay_mounts") bay_locations() bay_standoffs();
// One bay, portable unpowered fixture. Tap the three pilot holes after printing.
if(PART=="bay_power_jig") translate([0,24,6]) {
    translate([0,-24,-6]) cube([52,24,2]);
    bay_standoffs();
}
if(PART=="shell" || PART=="assembly") color("#34383c") shell();
if(PART=="lid" || PART=="assembly") color("#3e4246") lid();
if(PART=="sled") sled();
if(PART=="pads" || PART=="assembly") color("#545954") in_drawers() pads();
if(PART=="drive_limit") in_drawers() drive_body(true);
// Open-centre gauge for drawer intake only. No SATA mating blade on the gauge.
if(PART=="drive_gauge") difference(){
    drive_body(true);
    translate([9,23,0]) cube([sled_width-18,85,DRIVE_H+2]);
}
module lock_locations(){
    for(cx=centres) translate([cx,.20,14.95]) children();
}
if(PART=="rotor") lock_rotor();
if(PART=="keeper") keeper();
// Single-bay cut of the production-envelope shell for an unpowered bench sample.
if(PART=="drawer_jig") intersection(){
    shell();
    cube([78.2,119,33.0]);
}
if(PART=="locks" || PART=="assembly") color("#b9a487") lock_locations() lock_rotor(LOCK_ANGLE);
if(PART=="keepers" || PART=="assembly") color("#727e81") lock_locations() keeper();
if(PART=="axles" || PART=="assembly") color("#b8b9b7") lock_locations() lock_axle();
if(PART=="keeper_screws" || PART=="assembly") color("#a5a8a9") lock_locations() keeper_screws();
if(PART=="rails") rails();
if(PART=="assembly") color("#747984") drawers();
if(PART=="board" || PART=="assembly") color("#27755c") board();
if(PART=="fan" || PART=="assembly") color("#585e64") fan();
if(PART=="drives" || PART=="assembly") color("#9da5ad") drives();
if(PART=="headers" || PART=="assembly") color("#acaa9f") headers();
// Complete single-sided 2280 card bodies, on top of the PCB under the lift-off fan.
if(PART=="ssds" || PART=="assembly") color("#48634b")
    for(x=[15,41,67,93]) translate([x,9,40.1]) cube([22,80,2.3]);
// Two unplugged-drive service corridors. Final plug offset depends on the actual drive.
if(PART=="sata_space")
    for(cx=centres) {
        // 54 mm coupon at either handed offset (+/-4.80 mm); 14 mm PCB height.
        translate([cx-31.8,116.9,15.20]) cube([63.6,18.15,14]);
        translate([cx-11,135.05,18]) cube([22,14,12]);
        translate([cx-8,141,29.9]) cube([16,8,6.8]);
    }

// Separate replaceable strap under the lid, two M2 x 5 screws in blind holes.
// Release by pressing the recessed end forward through the existing I/O aperture.
module latch(released=false) {
    travel = released ? .95 : 0;
    difference() {
        translate([130,143,62]) cube([14,9.1,2]);
        for(x=[132.5,140.5]) translate([x,146.5,61.9]) cylinder(d=2.3,h=2.2);
    }
    translate([133,0,0]) rotate([90,0,90]) linear_extrude(8)
        polygon([[150.90,62.5],[152.05,62.5],[152.05-travel,54.8],
                 [152.05-travel,53.6],[153.30-travel,53.6],
                 [153.30-travel,53.15],[152.05-travel,51.5],
                 [152.05-travel,50.7],[150.90-travel,50.7]]);
}
if(PART=="latch" || PART=="assembly") color("#969a91") latch();
if(PART=="latch_released") latch(true);
