// HRS TM21R-5C-88-LP(50) mechanical screening only. See EDC-122760-50-02.
use <Para_Box_v1.2_RK3572.scad>
PART="section"; // [section,top,sunk,panel,window]
module bodies(board_z){
    // Nominal shield only. Rear solder tails and spring deflection excluded.
    for(cx=[21,40]) translate([cx-8,81.8-21,board_z]) cube([16,21,13.4]);
}
module panel(){
    // Reference cutout 16.4 x 14.1 with central lock lever notch min. 4.5 x 0.6.
    for(cx=[21,40]) {
        translate([cx-8.2,80,3.8]) cube([16.4,2,14.1]);
        translate([cx-2.25,80,17.9]) cube([4.5,2,.6]);
    }
}
if(PART=="top") bodies(8.3);
if(PART=="sunk") bodies(15.8-13.4);
if(PART=="panel") panel();
if(PART=="window") translate([10,80,3.8]) cube([100,2,12]);
if(PART=="section") intersection() {
    union(){color("#5b6165") hood(); color("#535c60") base(); color("#337458") board();
            color("#9bc29b") battery(true); color("#b37860") bodies(15.8-13.4);}
    translate([20,0,0]) cube([2,83,24]);
}
