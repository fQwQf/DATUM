// Candidate finished pouch bodies from the Shenzhen LiPol 3.7 V catalogue.
// Assembly coordinates, mm. Tab edge, positive tolerances and routing height are RFQ assumptions.
use <../../shared/cad/future-battery.scad>
COUNT = 4; // [4,6,8]
VIEW = "review"; // [review,body,maximum,tabs,channels]
function cell_rows(n) =
    assert(n==4 || n==6 || n==8)
    // model, mAh, catalogue thickness/width/length, left-half x/y, tabs towards +X (else +Y)
    concat(n==4 ? [["LP4069110",4200,4.0,69,110,38.5,7,true]] :
                  [["LP434767",1700,4.3,47,67,33.75,7,false],
                   ["LP416067",2700,4.1,60,67,88.5,7,false]],
           [["LP2939113",1500,2.9,39,113,25.5,80.5,true]],
           n==8 ? [["LP261755",200,2.6,17,55,11.75,19,false]] : []);
function maximum_box(r) = r[7] ? [r[4]+.5,r[3]+.5,r[2]+.2] : [r[3]+.5,r[4]+.5,r[2]+.2];
module mirrored_halves() {
    children();
    translate([308,0,0]) mirror([1,0,0]) children();
}
module catalog_geometry(n,part) {
    for(r=cell_rows(n)) mirrored_halves() translate([r[5],r[6],seat("A14")+.15]) {
        m=maximum_box(r);
        if(part=="maximum") cube(m);
        if(part=="body") translate([.25,.25,0]) cube([m[0]-.5,m[1]-.5,r[2]]);
        if(part=="tabs") {
            if(r[7]) translate([m[0],0,0]) cube([3,m[1],m[2]]);
            else translate([0,m[1],0]) cube([m[0],3,m[2]]);
        }
    }
}
// Gross space for the pack maker's insulated interconnect, entirely inside the pack.
module catalog_channels() translate([0,0,seat("A14")+.15]) union() {
    translate([152,7,0]) cube([4,94,2.5]);
    translate([11,77.5,0]) cube([286,3,2.5]);
    for(x=[142,164]) translate([x,80.5,0]) cube([2,39.5,2.5]);
}
if(VIEW=="review") {
    %future_pack("A14");
    color("#648fa7") catalog_geometry(COUNT,"body");
    color("#dba652") catalog_geometry(COUNT,"tabs");
    color("#72a991") catalog_channels();
    color("#aa6655") protection("A14");
}
if(VIEW=="channels") catalog_channels();
if(VIEW=="body" || VIEW=="maximum" || VIEW=="tabs") catalog_geometry(COUNT,VIEW);
