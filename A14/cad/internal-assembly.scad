// Current flat A14 service layout, coordinates in mm. All three SKUs are sealed stock packs.
// Select a physical configuration before export. Battery voltage and connectors differ by SKU.
use <A14-lemur-fit.scad>
use <DATUM_A14_v44_Fanless.scad>
use <A14-stock-retail.scad>
use <../../shared/cad/laptop-mounts.scad>
use <../../shared/cad/cover-fasteners.scad>
use <../../shared/cad/DATUM_v44_common.scad>
PACK="lemur"; // [lemur,thinkbook,asus]
VIEW="layout"; // [layout,assembly,service,lower,upper,speaker_left,speaker_right,battery,wire_space,thinkbook_forward_trial,power_bay_trial,trial_board,trial_board_print,power_bay_gauge,trial_board_dxf]
TRIAL_FRONT_Y=2.67; // ThinkBook front edge for the diagnostic view, mm from the front datum.
LID_OPEN_ANGLE=105;
$fn=36;

// Catalogued inch dimensions include one half last digit when used as an upper bound.
function battery_spec(id) = id=="lemur" ? [9.76,3.92,.21,3.20] :
                            id=="thinkbook" ? [9.26,3.37,.21,3.20] :
                            assert(id=="asus") [11.90,4.50,.14,9.80];
function battery_size(id) = let(s=battery_spec(id)) [s.x*25.4+.127,s.y*25.4+.127,s.z*25.4];
function battery_origin(id) = [(308-battery_size(id).x)/2,battery_spec(id)[3],.775];
module battery_body(id,screened=false) {
    d=battery_size(id);
    translate(battery_origin(id)) cube([d.x,d.y,screened?(d.z+.127)*1.10+.20:d.z]);
}
module common_base(){
    difference(){
        trial_base("forward");
        // Enlarge the seat for the wide, thin pack. Stop before the six cover anchors.
        translate([2.60,9.55,.65]) cube([302.80,115,.12]);
    }
}
module on_speaker_side(right=false){
    if(right) translate([308,0,0]) mirror([1,0,0]) children();
    else children();
}
module speaker_axes(){
    for(y=[134,191]) translate([5.5,y,0]) children();
}
module speaker_bosses(){
    // Blind threads accessible after removing bottom cover. No cut reaches the exterior.
    speaker_axes() translate([0,0,3.45]) difference(){
        cylinder(d=4.8,h=2.38);
        translate([0,0,-.01]) cylinder(d=2.02,h=2.18);
    }
}
module speaker_body(){
    // Replaceable acoustic module envelope; final driver and outlet gasket require a sample.
    translate([10,126,1.10]) rounded_rect(19,76,4.4,2);
}
module speaker_flange(){
    // Carrier attaches to the outer rigid wall of the speaker enclosure only.
    difference(){
        union(){
            for(y=[134,191]) hull(){
                translate([5.5,y,2.45]) cylinder(d=4.8,h=1.0);
                translate([10.2,y-1.7,2.45]) cube([.4,3.4,1.0]);
            }
        }
        speaker_axes() translate([0,0,2.35]) cylinder(d=2.2,h=1.2);
        speaker_body();
    }
}
module speaker_screws(){
    // M2 x 3 pan head budget, seating at Z=2.45 with 2.0 mm thread engagement.
    speaker_axes() {
        translate([0,0,.90]) cylinder(d=3.8,h=1.55);
        translate([0,0,2.45]) cylinder(d=1.95,h=3);
    }
}
module module_screw_set(){
    for(r=[false,true]) on_speaker_side(r) speaker_screws();
}
module speaker_wires(){
    // Board-side disconnect volume per speaker, outside the battery removal footprint.
    for(r=[false,true]) on_speaker_side(r){
        translate([29,145.5,2.85]) cube([3.9,1.8,1.15]);
        translate([32.9,144.6,2.75]) cube([4.6,3.6,1.85]);
    }
}
// Keep the socket and a straight 5 mm unplug stroke free on each configuration.
// This is a mechanical reservation, not a shared connector or pin assignment.
module plug_space() {
    translate([142.5,142,2.75]) cube([23,6,2.5]);
    translate([143.5,132,2.85]) cube([21,10,2.4]);
}
module service_upper(){
    union(){
        upper_case("A14") common_base();
        for(r=[false,true]) on_speaker_side(r) speaker_bosses();
    }
}
module service_lower(){ lower_pan("A14") common_base(); }
module service_part(id,part){
    if(part=="upper") service_upper();
    if(part=="lower") service_lower();
    if(part=="pack" || part=="gauge") color("#577967") battery_body(id,part=="gauge");
    if(part=="keys") trial_part("forward","keyboard");
    if(part=="backer") trial_part("forward","backer");
    if(part=="electronics") for(n=["board","ssd","spreader","wifi","soc","tim","contacts"]) retail_part(true,n);
    if(part=="speakers") color("#495056") for(r=[false,true]) on_speaker_side(r) {
        speaker_body(); speaker_flange();
    }
    if(part=="speaker_screws") color("#858588") module_screw_set();
    if(part=="speaker_wires") color("#ba9562") speaker_wires();
    if(part=="board_screws") laptop_screws("A14");
    if(part=="cover") {cover_screw_set("A14");cover_rings("A14");}
    if(part=="interface") plug_space();
    if(part=="finger"){
        o=battery_origin(id);d=battery_size(id);
        translate([76,o.y+d.y+.40,1.05]) cube([25,8,2.5]);
    }
    if(part=="battery_lead" && id=="lemur") lemur_lead(battery_origin(id).y+battery_size(id).y);
}
if(VIEW=="layout" || VIEW=="assembly" || VIEW=="service")
    for(n=["pack","electronics","speakers","speaker_screws","speaker_wires","board_screws","battery_lead"]) service_part(PACK,n);
if(VIEW=="assembly" || VIEW=="service") {service_upper(); a14_lid(LID_OPEN_ANGLE);}
if(VIEW=="assembly") {service_lower();service_part(PACK,"cover");}
if(VIEW=="lower") service_lower();
if(VIEW=="upper") service_upper();
if(VIEW=="speaker_left" || VIEW=="speaker_right") on_speaker_side(VIEW=="speaker_right"){speaker_body();speaker_flange();}
if(VIEW=="battery") battery_body(PACK);
if(VIEW=="wire_space") {speaker_wires(); plug_space(); service_part(PACK,"battery_lead");}

// Highlight interference at the catalogued new-pack height with ±0.10 mm in-plane tolerance.
// Nominal layout, screened gauge and manufacture views continue to use battery_origin().
module thinkbook_trial_envelope(front_y, screened=false){
    size=battery_size("thinkbook");
    seat=battery_origin("thinkbook");
    translate([seat.x-.10, front_y-.10, seat.z])
        cube([size.x+.20, size.y+.20, screened ? (size.z+.127)*1.10+.20 : size.z]);
}
if(VIEW=="thinkbook_forward_trial"){
    %service_lower();
    %service_upper();
    color("#43878b",.5) thinkbook_trial_envelope(TRIAL_FRONT_Y);
    for(part=["lower","upper","keys","backer"])
        color("#e45b37") intersection(){
            thinkbook_trial_envelope(TRIAL_FRONT_Y);
            service_part("thinkbook",part);
        }
}

// Short-board outline study in assembly coordinates. The 12 mm nose projects
// into the rear-right battery gap; all four motherboard fasteners are retained.
module power_bay_nose(){
    // Front corners have a 1 mm radius. Square rear edge joins the original board.
    linear_extrude(.8) hull(){
        for(x=[229,271]) translate([x,127]) circle(r=1,$fn=36);
        translate([228,137]) square([44,1.05]);
    }
}
module power_bay_board(){
    union(){
        retail_part(true,"board");
        translate([0,0,1.95]) power_bay_nose();
    }
}
// 1 mm component setback and 2.0 mm installed height budget above the 0.8 mm board.
module power_bay_components(){translate([229,127,2.75]) cube([42,10,2.0]);}
if(VIEW=="trial_board") power_bay_board();
if(VIEW=="trial_board_print") translate([-30,-126,-1.95]) power_bay_board();
if(VIEW=="power_bay_trial"){
    service_part(PACK,"gauge");
    for(p=["speakers","speaker_wires","interface","finger","battery_lead"]) service_part(PACK,p);
    color("#467761") power_bay_board();
    color("#bc7d3f") power_bay_components();
}

// Small fit gauge uses the two existing right-hand board holes for registration.
// Install on an unpopulated chassis in place of the board.
module power_bay_gauge(){
    union(){
        intersection(){
            power_bay_board();
            translate([226,125,1.8]) cube([52,78,1.1]);
        }
        power_bay_components();
    }
}
if(VIEW=="power_bay_gauge") translate([-226,-126,-1.95]) power_bay_gauge();
// PCB-local datum matches the placement study: rear-left is (0,0), +Y to front.
if(VIEW=="trial_board_dxf") projection() scale([1,-1,1])
    translate([-30,-202,0]) power_bay_board();
