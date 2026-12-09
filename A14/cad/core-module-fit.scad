// Core-3588L, alternative CPU zone only, mm. The two PCB faces are parallel.
use <internal-assembly.scad>
PART="layout"; // [layout,host,carrier,module]
module host_trial() {
    difference() {
        power_bay_board();
        translate([110.5,148.5,1.8]) cube([51,46,1.2]);
    }
}
module cpu_carrier() {
    // Component aperture is provisional until the manufacturer's land pattern is received.
    difference() {
        translate([105,149,4.35]) cube([62,45,.80]);
        translate([124.8,159.5,4.2]) cube([22.4,26.4,1.2]);
    }
}
module core_module() {
    // Conservative full-face top-component gauge. The central underside gauge
    // represents the drawing's 22 x 26 zone. Z4.25 is the LGA mounting face.
    translate([111,149,1.05]) cube([50,45,3.2]);
    translate([125,159.7,4.25]) cube([22,26,.60]);
}
if(PART=="host" || PART=="layout") color("#54755d") host_trial();
if(PART=="carrier" || PART=="layout") color("#987448") cpu_carrier();
if(PART=="module" || PART=="layout") color("#58647b") core_module();
