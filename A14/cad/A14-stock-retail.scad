use <../../shared/cad/cover-fasteners.scad>
use <../../shared/cad/laptop-mounts.scad>
// Stock replacement packs in the A14; units mm. Flat selects the UX360UA pack.
use <DATUM_A14_v44_Fanless.scad>
use <zoned-internals.scad>
use <../../shared/cad/DATUM_v44_common.scad>
FLAT_BASE = false;
SHOW_INTERNALS = true;
LID_OPEN_ANGLE = 105;
$fn = 36;

module retail_reliefs() {
    // Lift the touchpad backing plate into the thicker front of the flat variant.
    translate([87,3,5.70]) cube([134,85,1.45]);
    // Lower the seat by 0.10; raise the ceiling by 0.10 only under the keyboard.
    translate([2.60,22.40,0.65]) cube([302.80,115.0,0.12]);
    translate([7.75,88.25,5.70]) cube([292.5,49.25,0.15]);
}

module retail_part(flat,part) {
    half_increment=0.127; // Half of the retailer's 0.01 inch display increment.
    w=(flat ? 11.90 : 11.33)*25.4+half_increment;
    d=(flat ? 4.50 : 4.43)*25.4+half_increment;
    t=(flat ? 0.14 : 0.12)*25.4;
    x=(308-w)/2; y=22.65; rear=y+d;
    seat=flat ? 0.775 : 0.95;
    if(part=="pack" || part=="gauge")
        color([0.17,0.22,0.25]) translate([x,y,seat])
            cube([w,d,part=="gauge" ? (t+half_increment)*1.10+0.20 : t]);
    if(part=="speakers")
        for(sx=[10,222]) color([0.28,0.30,0.34])
            translate([sx,3,1.1]) rounded_rect(76,19,4.4,2);
    if(part=="guides") {
        // Proposed locating stops; mounting ears and retention depend on samples.
        for(sx=[99,190]) translate([sx,y-1.15,0.75]) cube([16,0.75,1.6]);
        // On the flat base the stepped lower rim locates the wider battery sides.
        if(!flat) for(sx=[x-0.75,x+w+0.30]) translate([sx,47,0.75]) cube([0.45,37,1.6]);
        for(sx=[36,254]) translate([sx,rear+0.25,0.75]) cube([16,0.48,1.6]);
    }
    if(part=="finger") translate([137,y-8.2,seat]) cube([34,8,2.5]);
    if(part=="keyboard_margin")
        translate([8,88.5,flat ? 5.55 : 5.45]) cube([292,49,0.30]);
    if(part=="harness") {
        // Allow the stock tail to turn in front of the SSD, then enter J_BATT.
        translate([103,rear+0.12,3.0]) cube([121,140.8-rear-0.12,1.8]);
        translate([84,rear+0.12,3.0]) cube([99,147.6-rear-0.12,1.8]);
        // Edge-on speaker flex reserves run outside the pack, over the low guides.
        for(sx=[2.0,305.55]) translate([sx,13,3.0]) cube([0.45,132,1.5]);
        for(sx=[2,298]) translate([sx,12,3.0]) cube([8,1,1.5]);
        translate([2,145,3.0]) cube([35,1.5,1.5]);
        translate([271,145,3.0]) cube([35,1.5,1.5]);
        translate([201,202,3.55]) cube([8,7,1.3]);
    }
    for(n=["board","ssd","spreader","wifi","soc","tim","backer","contacts"])
        if(part==n) a14_zoned(flat,n);
}

SERVICE_PART="assembly"; // [assembly,upper,lower,board,screws,cover_screws,keepers]
module retail_base(flat){
    difference(){
        a14_base(false,flat);
        if(flat) retail_reliefs();
    }
}
if(SERVICE_PART=="lower" || SERVICE_PART=="assembly") lower_pan("A14") retail_base(FLAT_BASE);
if(SERVICE_PART=="upper" || SERVICE_PART=="assembly") upper_case("A14") retail_base(FLAT_BASE);
if(SERVICE_PART=="assembly") a14_lid(LID_OPEN_ANGLE);
if(SERVICE_PART=="screws" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) laptop_screws("A14");
if(SERVICE_PART=="board") retail_part(FLAT_BASE,"board");
if(SERVICE_PART=="assembly" && SHOW_INTERNALS)
    for(n=["pack","speakers","guides","board","ssd","spreader","wifi","soc","tim","backer","contacts"])
        retail_part(FLAT_BASE,n);

if(SERVICE_PART=="cover_screws" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) cover_screw_set("A14");
if(SERVICE_PART=="keepers" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) cover_rings("A14");
