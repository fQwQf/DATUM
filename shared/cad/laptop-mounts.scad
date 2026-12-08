// Base tooling for the current retail A14 and P15, in assembly coordinates (mm).
use <board-mounts.scad>
use <cover-fasteners.scad>
use <DATUM_v44_common.scad>

function service_split(m) = m=="A14" ? 1.50 : 2.35;
function deck_z(m) = m=="A14" ? 5.75 : 10.20;
function pcb_top(m) = m=="A14" ? 2.75 : 4.20;
function screw_length(m) = m=="A14" ? 3 : 4;

// Rebuild only the perimeter of the original undercut. Follow the original
// bevel instead of adding an internal ledge into the battery keepout.
module laptop_rim(m) {
    a=m=="A14"; w=a?308:348; d=a?218:238; h=a?3.0:4.2; inset=a?2.8:3.4;
    r=a?3.2:3.5; inner=a?2.61:3.35;
    difference(){
        intersection(){
            hull(){
                translate([inset,inset,0]) rounded_rect(w-2*inset,d-2*inset,.01,max(1,r-1.2));
                translate([0,0,h]) rounded_rect(w,d,.01,r);
            }
            translate([0,0,a?.74:.99]) cube([w,d,a?1.41:2.06]);
        }
        translate([inner,inner,0]) rounded_rect(w-2*inner,d-2*inner,4,2.2);
    }
}

// The keyboard opening spans the forward mounts of P15. Bridge from each
// side deck, below its keyboard, with a solid rib ending on the screw boss.
module laptop_posts(m) {
    z=pcb_top(m);
    difference() {
        union() {
            for(p=board_mounts(m)) let(o=board_origin(m),x=o[0]+p[0],y=o[1]-p[1])
                translate([x,y,z]) cylinder(d=4.8,h=(m=="P15" && y<120 ? 7.7 : deck_z(m)+.03)-z,$fn=48);
            if(m=="P15") for(side=[0,1])
                translate([348*side,0,0]) scale([side==0?1:-1,1,1]) {
                    translate([4,109,5.1]) cube([9,10,5.13]);
                    translate([8,110,5.1]) cube([43,8,2.6]);
                }
        }
        // Model the thread by its major diameter so the installed screw is
        // a separate solid. The drawing specifies the tapping blank and depth.
        at_board_mounts(m) translate([0,0,z-.01])
            cylinder(d=2.02,h=m=="A14"?2.76:4.51,$fn=48);
    }
}
module laptop_screws(m) {
    z=board_origin(m)[2]; length=screw_length(m);
    color("#777b7c") at_board_mounts(m) {
        translate([0,0,z-1.1]) difference(){
            cylinder(d=4,h=1.1,$fn=48);
            // Shallow hex representation, not a tool drawing.
            translate([0,0,-.01]) cylinder(d=1.3/cos(30),h=.8,$fn=6);
        }
        translate([0,0,z-.01]) cylinder(d=2,h=length+.01,$fn=48);
    }
}
module head_reliefs(m){
    if(m=="A14") at_board_mounts(m) translate([0,0,.55]) cylinder(d=5.2,h=.3,$fn=48);
}
module joint_mask(m,clearance=false){
    a=m=="A14"; w=a?308:348; d=a?218:238; s=service_split(m);
    inset=(a?2.10:2.34)-(clearance?.12:0);
    translate([-5,-5,-5]) cube([w+10,d+10,s+5]);
    translate([inset,inset,-1]) rounded_rect(w-2*inset,d-2*inset,s+1+.36+(clearance?.10:0),2.2);
}
module lower_pan(m){
    difference(){
        union(){
            intersection(){ union(){children(); laptop_rim(m);} joint_mask(m); }
            cover_lands(m);
        }
        cover_lower_cuts(m);
        head_reliefs(m);
    }
}
module upper_case(m){
    difference(){
        union(){
            difference(){
                union(){children(); laptop_rim(m); laptop_posts(m);}
                joint_mask(m,true);
            }
            cover_anchors(m);
        }
        cover_upper_cuts(m);
    }
}
