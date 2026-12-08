// Flat exterior, service split at the original lower bevel transition.
use <../../shared/cad/DATUM_v44_common.scad>
use <../../shared/cad/board-mounts.scad>
W=118; D=82; H=18; R=3; $fn=36;
PART="assembly"; // [assembly,base,hood,board,pack,gauge,cables,ssd,wifi]
module original_shell() {
 difference(){
    union(){
        hull(){ translate([2.0,2.0,0]) rounded_rect(W-4.0, D-4.0, 0.01, 1.5); translate([0,0,2.5]) rounded_rect(W, D, 0.01, R); }
        translate([0,0,2.5]) rounded_rect(W, D, H - 3.7, R);
        hull(){ translate([0,0,H-1.2]) rounded_rect(W, D, 0.01, R); translate([1.2,1.2,H-0.01]) rounded_rect(W-2.4, D-2.4, 0.01, R-1.2); }
    }
    translate([2.0, 2.0, 1.2]) rounded_rect(W-4, D-4, H-3.2, 1.8);
    // Front 2.5kV Isolated Phoenix Terminal + 14P GPIO + USB-C 3.0 OTG
    translate([10, -1, 4.2]) cube([34, 5, 8.8]);
    translate([52, -1, 5.2]) cube([26, 5, 7.0]);
    translate([88, -1, 7.0]) cube([9.5, 5, 3.5]);
    // Rear Dual Native 1GbE + HDMI 2.1 + USB-A + 5V/PD USB-C
    translate([10, D-4, 3.8]) cube([100, 6, 12.0]);
    // Mark #1 CNC engraving (top-left golden margin)
    translate([14.0, D - 18.0, H - 0.25]) cube([16.5, 2.2, 0.5]);
    translate([14.0, D - 23.1, H - 0.25]) cube([10.2, 2.2, 0.5]);
}
}

// Flexible tabs seat in blind pockets on the inside of the upper sidewalls.
// Chamfered return faces allow the bottom tray to be released on the bench.
module tab_positions(){
    for(y=[17,57]) {
        translate([0,y,0]) children();
        translate([W,y,0]) mirror([1,0,0]) children();
    }
}
module tab(){
    translate([0,7,0]) rotate([90,0,0]) linear_extrude(7)
        polygon([[2.15,1.17],[3.05,1.17],[3.05,6.15],[2.12,6.15],
                 [1.73,5.7],[1.73,5.35],[2.15,4.95]]);
}
module base(){
    intersection(){ original_shell(); cube([W,D,2.50]); }
    tab_positions() tab();
    at_board_mounts("Box") difference(){
        translate([0,0,1.15]) cylinder(d=5.4,h=5.95);
        translate([0,0,3.1]) cylinder(d=1.60,h=4.1);
    }
    // Rear and side stops sit outside the insulated pack. Leave the tail side open.
    translate([13.6,21,1.18]) cube([.9,33,2]);
    translate([103.7,41,1.18]) cube([.9,18,2]);
    for(x=[27,81]) translate([x,72.8,1.18]) cube([10,.9,2]);
}
module hood(){
    difference(){
        intersection(){ original_shell(); translate([0,0,2.50]) cube([W,D,H]); }
        tab_positions() translate([1.48,-.3,4.85]) cube([1.8,7.6,1.65]);
    }
}
module board(){
    difference(){ translate([4,4,7.1]) cube([110,74,1.2]); board_drills("Box"); }
}
module battery(gauge=false){
    // CS-SMA207SL family: SKU and retail dimensions are recorded in the stock table.
    w=3.44*25.4; d=2.60*25.4; t=.15*25.4;
    translate([15.2,5.6,1.45])
        cube([w+.127,d+.127,gauge ? (t+.127)*1.10+.20+.50 : t]);
}
module cables(){
    // Low-level service flex corridor, leading to the board beside the pack.
    translate([102.95,8,2.4]) cube([5,8.1,2.2]);
    translate([102.95,16,2.4]) cube([9,20,2.2]);
    translate([105,20,4.6]) cube([6,8,2.4]);
}
if(PART=="base" || PART=="assembly") color("#454a4e") base();
if(PART=="hood" || PART=="assembly") color("#34383c") hood();
if(PART=="board" || PART=="assembly") color("#27755c") board();
if(PART=="pack" || PART=="assembly") color("#8aab9c") battery();
if(PART=="gauge") battery(true);
if(PART=="cables") cables();
// Single-sided removable card bodies. Socket stack target +4.1 from PCB top.
if(PART=="ssd" || PART=="assembly") color("#536f88") translate([9,23,12.4]) cube([80,22,2.3]);
if(PART=="wifi" || PART=="assembly") color("#947e9a") translate([91,28,12.4]) cube([22,30,2.4]);
