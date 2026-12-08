// Standalone front-side machining study. Coordinates match the closed v44 lid:
// Y=0 camera edge, Y=depth hinge, Z=0 display face, +Z towards the engraved back.
use <DATUM_v44_common.scad>
MODEL = "P15";             // A14, P15
PART = "shell";            // blank, shell, coupon, envelope, gauge, overlay
CASE = "ny1_long";         // P15: ny1_long, ny1_short, nz1; A14: matebook14, fhd_reference
$fn = 48;

assert(MODEL=="A14" || MODEL=="P15");
a14 = MODEL=="A14";
w = a14 ? 308 : 348;
d = a14 ? 218 : 238;
h = a14 ? 3.6 : 4.8;
side = a14 ? 4.5 : 5.8;
top = 5.5;
hinge = a14 ? 9 : 8.5;
skin = 0.90;               // before the existing 0.22 mm engraving
front = 0.40 + 0.15;       // removable trim + front pad (stack allowance)
rear = 0.20;               // compressed rear support
z_allow = 0.15;            // provisional combined bow and stack variation
xy_allow = 0.30;           // handling/gauge growth per side
limit = h-skin-front-rear-z_allow;

function dims(c) =
    c=="ny1_long"  ? [334.47,222.92,3.00] :
    c=="ny1_short" ? [334.47,214.92,2.45] :
    c=="nz1"       ? [334.47,214.92,4.60] :
    c=="matebook14" ? [301.51,208.61,2.75] :
    c=="fhd_reference" ? [290.23,212.78,2.10] : undef;

module blank(){
    datum_v44_lid(w,d,h,a14?1.25:1.40,a14?24:28,a14?3.2:3.5);
}

module shell(){
    difference(){
        blank();
        translate([side,top,-1])
            rounded_rect(w-2*side,d-top-hinge,h-skin+1,1.25);
    }
}

// Bounding cuboid including any tail. The 2.8K A14 body has no verified OD.
// fhd_reference uses the drawing maximums of the older FHD+ assembly.
module envelope(screened=false){
    assert((a14 && (CASE=="fhd_reference" || CASE=="matebook14")) ||
           (!a14 && (CASE=="ny1_long" || CASE=="ny1_short" || CASE=="nz1")));
    s=dims(CASE);
    grow=screened ? xy_allow : 0;
    translate([(w-s.x)/2-grow,top+0.24+xy_allow-grow,front])
        cube([s.x+2*grow,s.y+2*grow,s.z+(screened ? rear+z_allow : 0)]);
}

// Print flat as drawn, slot parallel to the bed. Calibrate with feeler gauges.
module coupon(){
    linear_extrude(8)
        difference(){
            square([24,10+limit]);
            translate([6,5]) square([19,limit]);
        }
}

assert(PART=="blank" || PART=="shell" || PART=="coupon" || PART=="envelope" ||
       PART=="gauge" || PART=="overlay");
if(PART=="blank") blank();
if(PART=="shell") shell();
if(PART=="coupon") coupon();
if(PART=="envelope") envelope();
if(PART=="gauge") envelope(true);
if(PART=="overlay"){
    color([0.27,0.30,0.33,0.55]) shell();
    color([0.20,0.64,0.62]) envelope();
    color("tomato") intersection(){ shell(); envelope(true); }
}
