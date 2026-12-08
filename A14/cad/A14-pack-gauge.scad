// Flat A14, original keyboard. Inert tooling dimensions in mm, pack-local coordinates.
// The flat-bottom trial defines the design footprint and installation pose.
use <A14-lemur-fit.scad>
PART = "pair"; // [pair,left,right,in_case,metadata]
SEAT = 0.775;
GROWTH = 1.10;
STACK = 0.20;
NET_GAP = 0.50;
XY_BUDGET = 0.20; // 0.10 installation + up to 0.10 optical registration per axis
W = pack_w(); D = pack_d();
// ID, xmin, ymin, xmax, ymax, conservative new-pack upper limit including metrology error
regions = [
    ["K",0,85.0,W,D,3.70],
    ["PL",0,0,56.7,85.0,5.52], ["PR",191.3,0,W,85.0,5.52],
    ["RL",56.7,0,57.7,85.0,5.15], ["RR",190.3,0,191.3,85.0,5.15],
    ["RF",57.7,0,190.3,0.5,5.15], ["RB",57.7,84.1,190.3,85.0,5.15],
    ["T",57.7,0.5,190.3,84.1,4.88]
];
HEIGHTS = [for(r=regions) r[5]];
function top(t,screened) = screened ? GROWTH*t+STACK : t;
module envelope(heights,screened=true) {
    assert(len(heights)==len(regions));
    union() for(i=[0:len(regions)-1]) {
        r=regions[i];
        translate([r[1],r[2],0]) cube([r[3]-r[1],r[4]-r[2],top(heights[i],screened)]);
    }
}
// Unequal tongues identify front/back. The loose seam is only for printing on small beds.
module left_mask(gap=0) {
    split=W/2;
    linear_extrude(12) offset(delta=gap)
        polygon([[-5,-5],[split,-5],[split,20],[split+6,20],[split+6,33],
                 [split,33],[split,62],[split+3,62],[split+3,71],[split,71],
                 [split,D+5],[-5,D+5]]);
}
module gauge(part,heights=HEIGHTS) {
    if(part=="left") intersection(){envelope(heights);left_mask(-0.10);}
    if(part=="right") difference(){envelope(heights);left_mask(0.10);}
}
if(PART=="metadata") {
    echo([W,D,pack_x(),pack_y("forward"),SEAT,GROWTH,STACK,NET_GAP,XY_BUDGET,regions]);
} else if(PART=="in_case") {
    %trial_shell("forward",105);
    color("#397d84") translate([pack_x(),pack_y("forward"),SEAT]) envelope(HEIGHTS);
} else if(PART=="pair") {
    color("#4c807c") gauge("left");
    color("#697a93") translate([1.2,0,0]) gauge("right");
} else if(PART=="left" || PART=="right") {
    // Local, bed-centred coordinates with Z=0 on the print bed.
    translate([PART=="right"?-W/2:0,0,0]) gauge(PART);
} else assert(false,"Unknown tool view");
