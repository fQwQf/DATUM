// Core-3588L, alternative CPU zone only, mm. The two PCB faces are parallel.
use <internal-assembly.scad>
use <core-host-power.scad>
use <core-dock.scad>
PART="layout"; // [layout,host,carrier,module,loader,loader_open,support,power,docked,springs,rails,dock_heads]
module host_trial() {
    difference() {
        power_bay_board();
        dock_drills();
        translate([110.5,148.5,1.8]) linear_extrude(1.2) routed_rectangle(51,46);
    }
}
module routed_rectangle(w,d) {
    // A 1 mm router leaves R0.50 internal corners.
    translate([.5,.5]) offset(r=.5, $fn=64) square([w-1,d-1]);
}
module cpu_carrier() {
    // The provisional opening clears visible components and retains the photographed metal perimeter.
    difference() {
        translate([105,149,4.35]) linear_extrude(.80) routed_rectangle(62,45);
        translate([126.65,161.00,4.2]) linear_extrude(1.2) routed_rectangle(19.05,22.85);
    }
}
module core_module() {
    // Rear component estimate from both figures on pp. 5–6, in the orientation
    // with the clipped corner at front-right. Official tolerances remain open.
    translate([111,149,1.05]) cube([50,45,3.2]);
    translate([126.95,161.30,4.25]) cube([18.45,22.25,.60]);
}
if(PART=="host" || PART=="layout") color("#54755d") host_trial();
if(PART=="carrier" || PART=="layout") color("#987448") cpu_carrier();
if(PART=="module" || PART=="layout") color("#58647b") core_module();

// J1 is on the underside. Its solder row is at (108,151.25).
// Closed height includes a 0.20 mm allowance over the nominal 1.00 mm body.
module loader_socket(open=false) {
    h = open ? 1.87 : 1.20;
    translate([105.50,150.45,4.35-h]) cube([5.00,4.40,h]);
}
if(PART=="loader" || PART=="layout") color("#ddd6c5") loader_socket();
if(PART=="loader_open") loader_socket(true);

// Conservative support area surrounding the segmented metal on the module.
// Local image coordinates start at the back-left and increase towards the front.
// This inspection overlay has no copper or assigned net.
if (PART=="support") color("#c49d59") translate([0,0,4.35]) linear_extrude(.05) difference() {
    translate([111+14.2,194-34.4]) square([21.9,25.6]);
    translate([111+15.4,194-33.25]) square([19.60,23.35]);
}

if(PART=="power" || PART=="layout") color("#56534c") host_power_parts();


// The docked trial raises the removable assembly by 0.10 mm at the upper stops.
if (PART=="docked") {
    color("#54755d") host_trial();
    translate([0,0,.10]) {
        color("#987448") cpu_carrier();
        color("#58647b") core_module();
        color("#ddd6c5") loader_socket();
    }
    color("#56534c") host_power_parts();
}
if (PART=="docked" || PART=="springs") color("#ba9946") dock_springs();
if (PART=="docked" || PART=="rails") color("#929ca4") dock_rails();
if (PART=="docked" || PART=="dock_heads") color("#666666") dock_screw_heads();
