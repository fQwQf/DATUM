module mark_cut(){translate([W/2,30,.30])linear_extrude(height=.07)mirror([1,0,0])text("DATUM  A14   /   SERVICE  T5   /   6 SCREWS",size=2.1,font="DejaVu Sans",halign="center");}
module service_mark(){intersection(){mark_cut();translate([0,0,.363])cube([W,D,.01]);}}
include <../../shared/cad/DATUM_family.scad>
include <../../shared/cad/DATUM_storage.scad>
TOUCH_MOUNT_TOP = 8.07; // upper face of the pressure-pad support
SSD_ANGLE=0; // service lift, 0..30 degrees with the cover removed
SSD_WITHDRAW=0; // additional withdrawal along the raised card, mm
PART = "assembly"; // assembly, bottom_cover, fascia, midframe, lid, slider

// DATUM A14 packaging prototype. Dimensions in mm, origin front/left/bottom.
// Component solids describe mechanical allowances and proposed registration only.
VIEW="assembly"; // assembly, internal, rear
LID_OPEN_ANGLE=105;
PRIVACY_ON=true;
KEY_TRAVEL=0; // 0..1.5 mm, visual stroke check
W=308;D=218;H_BASE=9.4;H_LID=4.0;R_CORNER=4;
PIVOT_Y=214.35;PIVOT_Z=9.8;LID_D=210.3;
HINGE_LEN=42;HINGE_R=3.55;HINGE_X=[23,W-23-42];
KB_W=292;KB_D=106;KB_Y=88.5;TP_W=130.9;TP_D=82.9;TP_Y=3.9; // 130 x 82 glass, 0.45 edge clearance
SW_W=26;SW_D=7.2;SW_X=W-46;SW_Y=D-19-SW_D/2;
SW_GAP=0.25;SW_TRAVEL=3.2;CAP_W=SW_W-2*SW_GAP-SW_TRAVEL;CAP_D=SW_D-2*SW_GAP;
ACTIVE_W=14*25.4*3/sqrt(13);ACTIVE_D=ACTIVE_W*2/3;
$fn=40;
module rounded_rect(w, d, h, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=h);
        translate([w-r, r, 0]) cylinder(r=r, h=h);
        translate([r, d-r, 0]) cylinder(r=r, h=h);
        translate([w-r, d-r, 0]) cylinder(r=r, h=h);
    }
}
module rect(x,y,z,w,d,h,r=1) { translate([x,y,z]) rounded_rect(w,d,h,r); }
module hole_at(p,z,h,d) { translate([p[0],p[1],z]) cylinder(h=h,d=d,$fn=28); }
module axial_barrel(x, length, radius) {
    translate([x,PIVOT_Y,PIVOT_Z]) rotate([0,90,0])
        cylinder(r=radius,h=length,$fn=64);
}
module side_transform(side) { if(side==0) children(); else translate([W,0,0]) mirror([1,0,0]) children(); }
module lid_pose() {
    translate([0,PIVOT_Y,PIVOT_Z]) rotate([-LID_OPEN_ANGLE,0,0])
        translate([0,-PIVOT_Y,0]) children();
}
module privacy_track() {
    translate([SW_X+0.08,SW_Y+0.08,H_BASE-1.45])
        rounded_rect(SW_W-0.16, SW_D-0.16, 0.90, 1.22);
}
module signal_inlay() {
    // Right-hand inlay is fully behind the cap at the non-private stop.
    translate([SW_X+SW_W-3.55, SW_Y+0.85,H_BASE-0.54])
        rounded_rect(2.85, SW_D-1.7, 0.17, 0.56);
}
module privacy_cap() {
    translate([SW_X+SW_GAP+(PRIVACY_ON ? 0 : SW_TRAVEL),
               SW_Y+SW_GAP, H_BASE]) difference() {
        // A narrow edge bevel catches light even when the cap is low.
        hull() {
            translate([0,0,-0.32]) rounded_rect(CAP_W,CAP_D,0.43,0.98);
            translate([0.24,0.24,0.33])
                rounded_rect(CAP_W-0.48,CAP_D-0.48,0.02,0.77);
        }
        for (i = [-2:2])
            translate([CAP_W*0.50+i*1.45, 1.15, 0.13])
                rounded_rect(0.43,CAP_D-2.3,0.50,0.20);
    }
}
module touch_surface() {
    translate([(W-TP_W)/2+0.45,TP_Y+0.45,H_BASE-1.18])
        rounded_rect(TP_W-0.9,TP_D-0.9,1.05,1.6);
}
module key_tray(){
    difference(){
        translate([(W-KB_W)/2+0.2,KB_Y+0.2,H_BASE-2.1])
            rounded_rect(KB_W-0.4,KB_D-0.4,0.85,1.8);
        for(k=KEYS)rect(k[0]-.22,k[1]-.22,7.1,k[2]+.44,k[3]+.44,1.4,1.45);
    }
}
module keycaps() {
    for (k=KEYS) translate([k[0],k[1],H_BASE-1.23-KEY_TRAVEL])
        hull() {
            rounded_rect(k[2],k[3],0.16,1.45);
            translate([0.58,0.58,1.48])
                rounded_rect(k[2]-1.16,k[3]-1.16,0.06,1.1);
        }
}
KEYS=[
    [11, 182.0, 21.733, 10.1, "Esc"],
    [34.833, 182.0, 17.761, 10.1, "F1"],
    [54.694, 182.0, 17.761, 10.1, "F2"],
    [74.556, 182.0, 17.761, 10.1, "F3"],
    [94.417, 182.0, 17.761, 10.1, "F4"],
    [114.278, 182.0, 17.761, 10.1, "F5"],
    [134.139, 182.0, 17.761, 10.1, "F6"],
    [154.0, 182.0, 17.761, 10.1, "F7"],
    [173.861, 182.0, 17.761, 10.1, "F8"],
    [193.722, 182.0, 17.761, 10.1, "F9"],
    [213.583, 182.0, 17.761, 10.1, "F10"],
    [233.444, 182.0, 17.761, 10.1, "F11"],
    [253.306, 182.0, 17.761, 10.1, "F12"],
    [273.167, 182.0, 21.733, 10.1, "Del"],
    [11, 164.5, 16.967, 15.3, "`"],
    [30.067, 164.5, 16.967, 15.3, "1"],
    [49.133, 164.5, 16.967, 15.3, "2"],
    [68.2, 164.5, 16.967, 15.3, "3"],
    [87.267, 164.5, 16.967, 15.3, "4"],
    [106.333, 164.5, 16.967, 15.3, "5"],
    [125.4, 164.5, 16.967, 15.3, "6"],
    [144.467, 164.5, 16.967, 15.3, "7"],
    [163.533, 164.5, 16.967, 15.3, "8"],
    [182.6, 164.5, 16.967, 15.3, "9"],
    [201.667, 164.5, 16.967, 15.3, "0"],
    [220.733, 164.5, 16.967, 15.3, "-"],
    [239.8, 164.5, 16.967, 15.3, "="],
    [258.867, 164.5, 36.033, 15.3, "Backspace"],
    [11, 146.5, 26.5, 15.3, "Tab"],
    [39.6, 146.5, 16.967, 15.3, "Q"],
    [58.667, 146.5, 16.967, 15.3, "W"],
    [77.733, 146.5, 16.967, 15.3, "E"],
    [96.8, 146.5, 16.967, 15.3, "R"],
    [115.867, 146.5, 16.967, 15.3, "T"],
    [134.933, 146.5, 16.967, 15.3, "Y"],
    [154.0, 146.5, 16.967, 15.3, "U"],
    [173.067, 146.5, 16.967, 15.3, "I"],
    [192.133, 146.5, 16.967, 15.3, "O"],
    [211.2, 146.5, 16.967, 15.3, "P"],
    [230.267, 146.5, 16.967, 15.3, "["],
    [249.333, 146.5, 16.967, 15.3, "]"],
    [268.4, 146.5, 26.5, 15.3, "\\"],
    [11, 128.5, 31.267, 15.3, "Caps"],
    [44.367, 128.5, 16.967, 15.3, "A"],
    [63.433, 128.5, 16.967, 15.3, "S"],
    [82.5, 128.5, 16.967, 15.3, "D"],
    [101.567, 128.5, 16.967, 15.3, "F"],
    [120.633, 128.5, 16.967, 15.3, "G"],
    [139.7, 128.5, 16.967, 15.3, "H"],
    [158.767, 128.5, 16.967, 15.3, "J"],
    [177.833, 128.5, 16.967, 15.3, "K"],
    [196.9, 128.5, 16.967, 15.3, "L"],
    [215.967, 128.5, 16.967, 15.3, ";"],
    [235.033, 128.5, 16.967, 15.3, "'"],
    [254.1, 128.5, 40.8, 15.3, "Enter"],
    [11, 110.5, 28.7, 15.3, "Shift"],
    [41.8, 110.5, 16.967, 15.3, "Z"],
    [60.867, 110.5, 16.967, 15.3, "X"],
    [79.933, 110.5, 16.967, 15.3, "C"],
    [99.0, 110.5, 16.967, 15.3, "V"],
    [118.067, 110.5, 16.967, 15.3, "B"],
    [137.133, 110.5, 16.967, 15.3, "N"],
    [156.2, 110.5, 16.967, 15.3, "M"],
    [175.267, 110.5, 16.967, 15.3, ","],
    [194.333, 110.5, 16.967, 15.3, "."],
    [213.4, 110.5, 16.967, 15.3, "/"],
    [258.867, 110.5, 16.967, 15.3, "↑"],
    [277.933, 110.5, 16.967, 15.3, "End"],
    [11, 92.5, 20.78, 15.3, "Ctrl"],
    [33.88, 92.5, 16.967, 15.3, "Fn"],
    [52.947, 92.5, 21.733, 15.3, "Super"],
    [76.78, 92.5, 19.827, 15.3, "Alt"],
    [98.707, 92.5, 94.187, 15.3, ""],
    [194.993, 92.5, 18.873, 15.3, "Alt"],
    [215.967, 92.5, 21.733, 15.3, "Ctrl"],
    [239.8, 92.5, 16.967, 15.3, "←"],
    [258.867, 92.5, 16.967, 15.3, "↓"],
    [277.933, 92.5, 16.967, 15.3, "→"],
    [232.367, 110.5, 24.5, 15.3, "Shift"]
];

// Base and screen hardware are placed in documented coordinate frames.
module bracket_frame(){translate([0,-20,-2.85])children();}
module screen_frame(){translate([0,-20,-1.5])children();}
module master_barrel(x,length,radius){translate([x,234.35,12.65])rotate([0,90,0])cylinder(h=length,r=radius,$fn=64);}
base_holes=[[27,217],[61,217],[44,226.5]];
lid_holes=[[3.1,191],[3.1,213],[45,227.3]];


module web(x1,x2) {
    hull() {
        translate([x1,229,6.0]) cube([x2-x1,3,1.5]);
        translate([x1,234.35,12.65]) rotate([0,90,0]) cylinder(h=x2-x1,r=3.55);
    }
}
module base_leaf() {
    difference() {
        union(){
            rect(23,213.6,6.0,42,18.5,1.5);
            for (x=[23,60]) web(x,x+5);
        }
        for (p=base_holes) hole_at(p,5.5,4,2.65);
        master_barrel(22,44,1.88);
        shaft_hex(22.95,.82,5.74);
        master_barrel(64.18,.87,2.60);
    }
}
module frame_lands() { // Integral lands merge with the C-frame roof at Z=10.6.
    difference(){
        union(){
            for (p=base_holes) hole_at(p,7.5,3.4,7.2);
            rect(1.3,214.5,9.7,64,5,1.15);
            for(p=base_holes) hull(){hole_at(p,9.7,1.15,5);hole_at([p[0],217],9.7,1.15,5);}
        }
        for(p=base_holes)hole_at(p,7.4,3.0,2.0);
    }
}
module shaft_hex(x,length,diameter){
    translate([x,234.35,12.65])rotate([0,90,0])cylinder(d=diameter,h=length,$fn=6);
}
module spindle(){
    difference(){
        union(){shaft_hex(23,.68,5.50);master_barrel(23.67,40.67,1.85);}
        master_barrel(61.79,2.60,.625);
    }
}
module shaft_retainer(){
    difference(){
        union(){master_barrel(62.34,2.01,.78);master_barrel(64.34,.64,2.40);}
        translate([64.64,234.35-1.55,12.65-.23])cube([.45,3.10,.46]);
    }
}
module rotor_local() {
    difference() {
        union() {
            translate([28.45,234.35,1.5]) rotate([0,90,0]) union(){
                cylinder(h=.48,r1=HINGE_R-.48,r2=HINGE_R);
                translate([0,0,.48])cylinder(h=30.14,r=HINGE_R);
                translate([0,0,30.62])cylinder(h=.48,r1=HINGE_R,r2=HINGE_R-.48);
            }
            // A full-width web is continuous from the sleeve to the steel lid rail.
            hull(){rect(29.1,225.6,2.45,29.8,3.5,1.3);
                   rect(29.1,234.35-1.3,1.9,29.8,1.7,1.3);}
        }
        translate([27,234.35,1.5]) rotate([0,90,0]) cylinder(h=34,r=1.91);
    }
}
module rail_blank() {
    union(){
        rect(0.7,186,2.45,4.8,42.8,1.3);
        rect(1.4,225.1,2.45,58.4,4.3,1.3);
    }
}
module lid_rail(){
    difference(){union(){rail_blank();rotor_local();} for(p=lid_holes)hole_at(p,2.3,1.8,2.18);}
}
module screw(p,z,head,shaft,head_h,shank_h) {
    hole_at(p,z,head_h,head);
    hole_at(p,z+head_h,shank_h,shaft);
}
module base_screws(){for(p=base_holes)screw(p,4.65,4.65,2.45,1.35,4.15);}
module lid_screws(){for(p=lid_holes)screw(p,1.6,3.65,1.95,0.85,2.45);}
module nutstrip() { // Captive steel anchors behind the rail in the lid perimeter.
    for(p=lid_holes)difference(){union(){hole_at(p,3.75,0.45,3.1);translate([p[0],p[1],4.16])cylinder(d=4.2,h=0.84,$fn=6);}hole_at(p,3.7,1.4,1.58);}
}

lanes=[[222,208,158,1.35],[141,127,82,1.15]];
function bezier(p,t)=pow(1-t,3)*p[0]+3*pow(1-t,2)*t*p[1]+3*(1-t)*t*t*p[2]+t*t*t*p[3];
function curve(p,n=20)=[for(i=[0:n])bezier(p,i/n)];

function fixed_elbow(l)=curve([[l[0],l[0]==141?189.0:PIVOT_Y-26,l[0]==141?2.43:3.60],
                              [l[0],l[0]==141?201.50:PIVOT_Y-13,l[0]==141?2.43:3.60],
                              [l[1]+10,PIVOT_Y,PIVOT_Z],[l[1],PIVOT_Y,PIVOT_Z]]);
function tail_z(l)=l[3]>1.2?1.86:2.02;
function tail_x(l)=l[2]-8.22;
function moving_elbow(l)=curve([[l[2],PIVOT_Y,0],[l[2]-4.97,PIVOT_Y,0],
                                [tail_x(l),PIVOT_Y-3.54,tail_z(l)],[tail_x(l),PIVOT_Y-8.1,tail_z(l)]]);
function base_route(i)=let(l=lanes[i])concat(i==0?[[l[0],185,3.60]]:[],fixed_elbow(l),[[l[2],PIVOT_Y,PIVOT_Z]]);
function lid_route(i)=let(l=lanes[i])concat(moving_elbow(l),[[tail_x(l),204.28,tail_z(l)]]);
function unit(v)=v/norm(v);
function tangent(p,i)=unit(p[min(len(p)-1,i+1)]-p[max(0,i-1)]);
function ring(p,i,r,n)=let(t=tangent(p,i),u=unit(cross(t,[0,0,1])),v=cross(t,u))
    [for(j=[0:n-1])p[i]+r*(u*cos(360*j/n)+v*sin(360*j/n))];
module tube(p,r,n=20){
    k=len(p);
    polyhedron(points=[for(i=[0:k-1])each ring(p,i,r,n)],
        faces=concat([[for(j=[0:n-1])j]],
            [for(i=[0:k-2],j=[0:n-1]) [i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n]],
            [[for(j=[n-1:-1:0])(k-1)*n+j]]),convexity=8);
}


// Connector envelopes for the service study; pin functions are panel-dependent.
// The CAD supplier datum faces the component (service) side of the PCB.
EDP_X=223; EDP_Y=143;
function smooth_unit(u)=u*u*(3-2*u);
function lerp(a,b,u)=a+(b-a)*u;
function fan_station(t,pull=0,bow=0)=let(y0=EDP_Y+5.60+pull,y=lerp(y0,185,t),u=smooth_unit(t),
    z=y<y0+9?lerp(4.585,3.30,smooth_unit((y-y0)/9)):y<172.0?3.30:lerp(3.30,3.60,smooth_unit(min(1,(y-172.0)/13.0))))
    [lerp(EDP_X,222,u)+bow*pow(sin(180*t),2),y,z,lerp(9.935,1.35,u),lerp(.185,1.35,u)];
function fan_centre(t,pull,bow)=let(q=fan_station(t,pull,bow))[q[0],q[1],q[2]];
function fan_length(pull,bow,j=0,nn=48)=j==nn?0:
    norm(fan_centre((j+1)/nn,pull,bow)-fan_centre(j/nn,pull,bow))+fan_length(pull,bow,j+1,nn);
function find_bow(pull,target,lo=0,hi=14,j=0)=let(m=(lo+hi)/2)
    j==16?m:(fan_length(pull,m)>target?find_bow(pull,target,lo,m,j+1):find_bow(pull,target,m,hi,j+1));
module edp_fan(pull=0){
    nn=48; ns=32; bow=pull==0?0:find_bow(pull,fan_length(0,0));
    polyhedron(points=[for(i=[0:nn])let(q=fan_station(i/nn,pull,bow))for(j=[0:ns-1])
        [q[0]+q[3]*cos(j*360/ns),q[1],q[2]+q[4]*sin(j*360/ns)]],
        faces=concat([[for(j=[0:ns-1])ns-1-j]],
            [for(i=[0:nn-1],j=[0:ns-1])[i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j]],
            [[for(j=[0:ns-1])nn*ns+j]]),convexity=10);
}
module display_receptacle_envelope(){
    translate([EDP_X-13.125,EDP_Y-2.50,4.12])cube([26.25,3.95,1]);
}
module display_plug_envelope(pull=0){
    // Conservative bounding sections of the vendor 40-position plug, stub and pull-tab.
    translate([EDP_X,EDP_Y+pull,0])union(){
        translate([-14.03,-3.91,4.115])cube([28.06,9.52,1.020]);
        translate([-11.51,-8.51,4.495])cube([23.02,4.62,.300]);
        translate([-5.47,-17.47,4.535])cube([10.94,8.98,.218]);
    }
}
// The two candidate MHF 4 plugs mate normally to the underside of the Wi-Fi module.
// The branches stay below it until clear of its rear edge. Both coaxial paths use Ø0.81.
function rf_x(i)=i==0?136.9:140.3;
function rf_y()=174.45;
function rf_branch_path(i)=[for(k=[0:50])let(t=k/50,y=lerp(rf_y()+5.55,189.0,t),
    rise=smooth_unit(min(1,max(0,(y-186.65)/2.35))))
    [lerp(rf_x(i),i==0?140.51:141.49,smooth_unit(t)),y,lerp(2.235,2.43,rise)]];
module rf_branches(){for(i=[0,1])tube(rf_branch_path(i),.405,28);}
module rf_plugs(){for(i=[0,1])translate([rf_x(i)-1.052,rf_y()-.968,1.708])cube([2.104,6.52,.934]);}
module rf_interface(){color([.65,.56,.30])rf_plugs();color([.12,.15,.15])rf_branches();}
module connector_study(pull=0){
    color([.52,.55,.53])display_receptacle_envelope();
    color([.79,.52,.17,.72])display_plug_envelope(pull);
    color([.58,.31,.13])edp_fan(pull);
}
module lane_tube(i,moving=false){
    if(moving)tube(lid_route(i),lanes[i][3]);else tube(base_route(i),lanes[i][3]);
}
module plain_guard(l,upper=false){
    a=l[2]+2; b=l[1]-2;
    difference(){
        intersection(){
            axial_barrel(a,b-a,3.3);
            translate([a-1,PIVOT_Y-4,PIVOT_Z+(upper?0:-4)]) cube([b-a+2,8,4]);
        }
        axial_barrel(a-0.5,b-a+1,2.25);
    }
    // Mounts sit forward of the clear bore. Top cover lifts radially off the wires.
    for(x=[a+4,b-4])difference(){
        translate([x-2.7,PIVOT_Y-6.9,PIVOT_Z+(upper?0:-2.9)])
            cube([5.4,4.55,upper?1.2:2.9]);
        hole_at([x,PIVOT_Y-4.9],PIVOT_Z-3.1,5,upper?1.78:1.25);
    }
}
// The cover screws clamp the cast deck tongue between the upper and lower saddles.
module fascia_fastener(p){
    difference(){
        union(){hole_at(p,PIVOT_Z+1.2,.60,2.70);hole_at(p,PIVOT_Z-4.80,6.01,1.56);}
        translate([p[0]-.88,p[1]-.16,PIVOT_Z+1.55])cube([1.76,.32,.30]);
    }
}
module upper_guard_screws(l){for(x=[l[2]+6,l[1]-6])fascia_fastener([x,PIVOT_Y-4.9]);}
D_HOLES=[[9,8],[299,8],[6.4,101],[301.6,101],[10,207],[298,207]];
module usb_audio_ports(){
    for(x=[-1,W-6])translate([x,177.4,3.5])cube([7,9.2,3.4]);
    translate([W-6,148.8,1.7])cube([7,14.4,5.6]);
    translate([W-6,130,4.9])rotate([0,90,0])cylinder(h=7,d=4.35);
}
module vents(){
    for(y=[140:3.4:165])translate([-1,y,2.1])cube([5,2.2,4.7]);
}
module battery_latches(){
    for(x=[26.8,278.2])for(y=[24,70])rect(x,y,1.05,3.0,7,5.5,0.6);
}
module case_posts(){
    for(p=D_HOLES)difference(){hole_at(p,1.49,6.91,5.7);hole_at(p,0.8,5.6,1.65);}
}
module inlet_plenum(z,h){
    intersection(){translate([0,0,z])rounded_rect(W,D,h,4);rect(-6,133,z,82,D-130,h,4);}
}
module feet(){
    for(x=[25,W-60])for(y=[9,201]){
        h=(x==25 && y==201)?0.80:0.47;
        hull(){rect(x+.16,y+.16,0,34.68,4.68,.10,2.30);rect(x,y,h-.10,35,5,.10,2.45);}
    }
}
module stock_cover(){
    difference(){
        union(){
            translate([0,0,.32])rounded_rect(W,D,.68,4);
            inlet_plenum(.95,.38);
            for(p=D_HOLES)hole_at(p,.94,.55,6.02);
        }
        inlet_plenum(.18,.50);
        for(p=D_HOLES){hole_at(p,.20,1.42,2.3);hole_at(p,.2,.81,4.2);}
        for(x=[32:3.1:66.1])for(y=[140.5,155.5])
            rect(x,y,.30,1.70,13.7,1.3,.82);
        for(x=[25,W-60])for(y=[9,201])
            rect(x-.05,y-.05,.14,35.1,5.1,(x==25 && y==201)?.68:.35,2.5);
    }
}
module cover(){difference(){stock_cover();mark_cut();}}
function key_profile()=[[-2.70,-0.53],[-1.56,-1.82],[1.36,-1.82],[2.65,-.60],
                        [2.65,.60],[1.52,1.82],[-1.38,1.82],[-2.70,.76]];
module fixed_key(l,clear=0){
    translate([l[1]-8-clear,PIVOT_Y,PIVOT_Z])rotate([90,0,90])
        linear_extrude(4.8+2*clear)offset(delta=clear)polygon(key_profile());
}
module fixed_collar(l){
    difference(){fixed_key(l);axial_barrel(l[1]-8.1,5,l[3]);}
}
module guard(l,upper=false){
    difference(){
        union(){
            plain_guard(l,upper);
            intersection(){
                axial_barrel(l[1]-9.1,7.05,3.3);
                translate([l[1]-10,PIVOT_Y-4,PIVOT_Z+(upper?0:-4)])cube([9,8,4]);
            }
        }
        axial_barrel(l[1]-9.15,7.15,l[3]+.32);
        fixed_key(l,.13);
    }
}

// The moving ferrule is an integral moulding on the harness outer jacket.
// Free space above the core preserves the outer lid skin.
function tail_path(l)=let(p=moving_elbow(l))concat([for (i=[16:20])p[i]],[[tail_x(l),204.43,tail_z(l)]]);
module tail_body(l,clear=0){
    p=tail_path(l);r=l[3];
    union(){
        intersection(){
            tube(p,r+.30+clear,40);
            translate([tail_x(l)-4,203,.34-clear])cube([9,8,2.74+2*clear]);
        }
        rect(tail_x(l)-3.44-clear,204.60-clear,1.21-clear,
             6.88+2*clear,2.92+2*clear,.70+2*clear,.40+clear);
    }
}
module tail_collar(l){
    difference(){tail_body(l);tube(concat(moving_elbow(l),[[tail_x(l),203.95,tail_z(l)]]),l[3],40);}
}
function keeper_pos(l,side)=[tail_x(l)+side*4.66,206.06];
module keeper_screw(p){
    difference(){
        union(){hole_at(p,.44,.63,3.60);hole_at(p,1.06,1.92,1.38);}
        translate([p[0]-1.14,p[1]-.19,.40])cube([2.28,.38,.33]);
    }
}
module lid_keepers(l){for(side=[-1,1])keeper_screw(keeper_pos(l,side));}
module lid_open_channel(l){
    path=concat(moving_elbow(l),[[tail_x(l),204.12,tail_z(l)]]);
    // Each hull is open in the service direction, including the curved entry.
    for(j=[0:len(path)-2])hull()for(k=[j,j+1]){
        translate(path[k])sphere(r=l[3]+(k<=15?.43:.19),$fn=28);
        translate([path[k][0],path[k][1],-1.7])cylinder(h=.1,r=l[3]+(k<=15?.43:.19),$fn=28);
    }
    hull()for(dy=[-.14,.14],dz=[0,-4])translate([0,dy,dz])tail_body(l,.13);
    for(side=[-1,1]){
        p=keeper_pos(l,side);
        hole_at(p,-.2,1.27,3.88);
        hole_at(p,1.06,2.21,1.10);
    }
}
// Front-left chassis datum. Nominal diaphragm Z6.20..6.52.
// Two independent openings in the keyboard diaphragm. One common removable film
// spans the PCIe and DDR capacitors; the aluminium between the apertures remains.
module rounded_hull_at(z,h,centres,r){
    hull() for(c=centres)
        translate([c[0],c[1],z])cylinder(r=r,h=h,$fn=64);
}
module phy_window(z,h){
    rect(175.70,160.35,z,4.10,3.90,h,.70);
    rounded_hull_at(z,h,[[179.2, 158.77], [179.2, 152.0], [181.975233, 151.925233], [182.272218, 152.222218], [183.84, 155.0], [182.322218, 157.622218], [181.0, 158.77]],.55);
}
module phy_film_outline(z,h){
    rounded_hull_at(z,h,[[175.5, 160.15], [178.45, 151.25], [181.225233, 151.175233], [182.725233, 151.175233], [183.022218, 151.472218], [184.59, 154.25], [184.59, 155.75], [180.0, 164.45], [175.5, 164.45]],.80);
}
module phy_film(){
    phy_film_outline(6.545,.025);
    difference(){phy_film_outline(6.52,.025);phy_window(6.515,.04);}
}
module stock_deck(){
    difference(){
        translate([0,0,1.0])rounded_rect(W,D,8.4,4);
        translate([1.55,1.55,0.95])rounded_rect(W-3.1,D-3.1,7.10,2.75);
        rect(8,KB_Y,7.0,KB_W,KB_D,3.0,2);
        rect((W-TP_W)/2,TP_Y,7.7,TP_W,TP_D,2.6,2);
        rect(SW_X,SW_Y,H_BASE-1.45,SW_W,SW_D,2,1.3);
        for(x=HINGE_X)axial_barrel(x-0.45,HINGE_LEN+0.9,4.65);
        for(side=[0,1])side_transform(side){
            translate([28.1,PIVOT_Y-1.5,4.85])cube([31.8,9,9]);
            for(x=[23,60])hull(){
                translate([x-0.35,208.8,2.95])cube([5.7,3.6,1.5]);
                axial_barrel(x-0.35,5.7,4.55);
            }
        }
        for(l=lanes){
            translate([l[2]-14.5,PIVOT_Y-7.1,5.15])cube([l[0]+2.2-(l[2]-14.5),12,12]);
            tube(fixed_elbow(l),l[3]+0.5);
        }
        usb_audio_ports();vents();
    }
    case_posts();
    // Midframe diaphragm below the 1.5 mm key sweep. Four bridge tabs meet the deck.
    difference(){rect(10.35,92.15,6.2,284.8,101.2,0.32,0.75);phy_window(6.15,.43);}
    for(x=[18,284])rect(x,87.4,6.2,4.5,5.7,0.32,0.5);
    for(x=[18,284])rect(x,87.4,6.2,4.5,1.0,2.0,0.3);
    for(x=[100,208])rect(x,192.9,6.2,4.5,2.45,0.32,0.42);
    for(x=[100,208])rect(x,194.6,6.2,4.5,0.75,2.0,0.23);
    for(x=[26.8,278.2])for(y=[24,70])rect(x,y,6.50,3.0,7,1.7,0.6);
    // Four stepped threaded bosses register the carrier. A loose collar below the
    // PCB gives the screw 2.45 mm of engagement within the chassis depth.
    for(p=MB_H)difference(){
        union(){hole_at(p,6.00,.35,5.8);hole_at(p,3.45,2.57,3.05);}
        hole_at(p,3.42,2.59,1.65);
    }
    for(p=concat(LI_H,RI_H)) difference(){
        board_top=p[0]>=76 && p[0]<=274 ? 2.7 : 2.9;
        in_key_well=p[0]>10.35 && p[0]<295.15 && p[1]>92.15 && p[1]<193.35;
        hole_at(p,board_top,(in_key_well?6.35:8.13)-board_top,4.4);
        hole_at(p,board_top-0.05,3.3,1.65);
    }
    for(side=[0,1])side_transform(side)bracket_frame()frame_lands();
}
// These two tongues remain with the deck when the lower saddle is removed.
module deck_tongues(l){
    for(x=[l[2]+6,l[1]-6])difference(){
        rect(x-2.70,201.50,7.65,5.40,9.85,1.15,.55);
        hole_at([x,PIVOT_Y-4.9],7.55,1.35,1.78);
    }
}
module removable_saddle(l){
    difference(){
        union(){
            guard(l);
            for(x=[l[2]+6,l[1]-6])
                rect(x-2.70,PIVOT_Y-6.9,4.85,5.40,4.55,2.19,.40);
        }
        for(x=[l[2]+6,l[1]-6]){
            translate([x-2.85,PIVOT_Y-9.30,7.65])cube([5.70,6.44,2.35]);
            hole_at([x,PIVOT_Y-4.9],4.75,5.15,1.25);
        }
    }
}
module base_release(l,i){
    // The key and cable leave from the opened bottom case, without lifting the keyboard.
    path=base_route(i);
    for(j=[0:len(path)-2])hull()for(k=[j,j+1]){
        translate(path[k])sphere(r=l[3]+.20,$fn=20);
        translate([path[k][0],path[k][1],-.4])cylinder(r=l[3]+.20,h=.1,$fn=20);
    }
    hull(){fixed_key(l,.13);translate([0,0,-12])fixed_key(l,.13);}
    // Remove only material below the service area at the rear edge.
    translate([l[2]+1.8,PIVOT_Y-7.03,-.5])cube([l[1]-l[2]-3.6,10.5,PIVOT_Z+.51]);
}

module deck(){
    union(){
        difference(){stock_deck();inlet_plenum(.98,.38);front_thumb_cut();fascia_deck_seat();light_pipe(true);
            for(i=[0:1])base_release(lanes[i],i);}
        for(l=lanes)deck_tongues(l);
    }
}
module stock_screen_shell(){
    difference(){
        datum_lid_blank();
        rect((W-ACTIVE_W)/2-0.25,5.75,-0.12,ACTIVE_W+0.5,ACTIVE_D+0.5,1.76,1.0);
        for(side=[0,1])side_transform(side){
            rect(0.45,165.7,-0.1,5.3,43.6,2.4);
            rect(1.15,204.85,-0.1,59,4.85,2.4);
            for(p=lid_holes){
                hole_at([p[0],p[1]-20],2.20,0.50,3.15);
                translate([p[0],p[1]-20,2.65])cylinder(d=4.26,h=0.87,$fn=6);
            }
            translate([22.6,209,-0.1])cube([42.8,10,5]);
            translate([28.1,207.8,-0.1])cube([31.8,11,4.0]);
        }
        for(x=[16,W-65])rect(x,0.9,2.6,49,4.3,1.6,1.4);
        for(l=lanes){
            lid_open_channel(l);
            translate([l[2]+1,PIVOT_Y-7.25,-0.10])cube([l[1]-l[2]-2,9,2.28]);
            translate([l[1]-1,PIVOT_Y-5.5,-0.10])cube([12,7,0.65]);
        }
    }
}
module screen_shell(){difference(){stock_screen_shell();camera_holes();fascia_lid_relief();
    rect(1.26,BEZEL_START-.04,-.03,W-2.52,PIVOT_Y-7.13-BEZEL_START+.04,.26,.72);}}
module antenna_windows(){for(x=[16,W-65])rect(x+0.02,0.92,2.62,48.96,4.26,1.38,1.38);}
module active_screen(){rect((W-ACTIVE_W)/2,6,0.47,ACTIVE_W,ACTIVE_D,1.13,0.85);}
module battery(){rect(30,7.2,1.15,248,84,5.5,2.1);}
MB_H=[[82,135],[266,106],[266,181],[85,183]];
LI_H=[[5.5,174.5],[12.7,189.2]];
RI_H=[[292.2,124.4],[292.2,186.2]];
module pcb_holes(points){for(p=points)hole_at(p,0.5,3.2,2.15);}
module mainboard(){difference(){rect(76,99,5.10,198,91,0.90,2.0);
    for(p=MB_H)hole_at(p,4.95,1.20,3.40);
    for(p=[[158.25,105],[158.25,125]])hole_at(p,4.95,1.20,p[1]==125?1.60:1.10);
    hole_at([80,115],4.95,1.20,2.60);
    for(p=THERMAL_H)hole_at(p,4.95,1.20,2.60);
    // Open rear-edge cutouts for the stationary hinge harness.
    for(slot=[[141,186.5],[222,183.5]])hull()for(y=[slot[1],192])hole_at([slot[0],y],4.92,1.30,7.0);}}
module io_left(){difference(){rect(2,171,2.0,18,21,0.9,1);pcb_holes(LI_H);}}
module io_right(){difference(){rect(289,121,2.0,17,71,0.9,1);translate([295.1,148.9,1.7])cube([13,14.2,2]);pcb_holes(RI_H);}}
module port_models(){
    for(x=[1.7,297.7])rect(x,177.8,3.75,8.6,8.4,2.9,0.75);
    rect(295.4,149.3,2.0,11.1,13.4,5,0.7);
    translate([296,130,4.9])rotate([0,90,0])cylinder(h=10.4,d=3.7);
}
module fan(){translate([49,154,1.56])cylinder(d=44,h=4.39,$fn=64);}
module duct(){difference(){rect(1.58,140,1.9,27,25,4.15,1.5);translate([49,154,0])cylinder(r=22.1,h=8,$fn=64);translate([0,141.2,2.15])cube([31,22.6,5]);translate([13.4,152.3,4.14])cube([5.2,15.0,.68]);}}
module finstack(){for(y=[142:1.65:164])rect(7,y,1.95,14,0.48,3.10,0.2);}
// Service side faces the floor. The 2280 datum is its notched free end.
THERMAL_H=[[159,130.5],[180,130.5],[159,179.5],[180,179.5]];
module thermal_anchor(){for(p=THERMAL_H)difference(){
    union(){hole_at(p,2.10,3.00,3.65);hole_at(p,5.10,.9,2.5);}
    hole_at(p,2.08,3.62,1.62);
}}
module thermal_screws(){for(p=THERMAL_H)screw(p,1.36,3.80,2,.54,2.40);}
// Spring fingers bridge from fixed chassis holes to the floating copper shoe.
// Spring rate, soldered joint and screw shoulder need a force/displacement test.
module thermal_springs(){for(p=THERMAL_H)difference(){
    union(){hole_at(p,1.90,.20,4.50);
        x=p[0]<170?165:185; y=p[1]<145?145:165;
        hull(){rect(p[0]-1.30,p[1]-.65,1.90,2.6,1.30,.20,.4);
               rect(x-1.30,y-.65,PLATE_Z-.20,2.6,1.30,.20,.4);}
        rect(x-1.30,y-.65,PLATE_Z-.20,2.6,1.30,.20,.4);}
    hole_at(p,1.40,1.05,2.15);
}}
module ssd(){translate([80,115,3.16]){m2_card(SSD_ANGLE,SSD_WITHDRAW);m2_packages(SSD_ANGLE,SSD_WITHDRAW);}}
module ssd_socket(){translate([80,115,3.16])m2_socket();}
module ssd_anchor(){
    difference(){hole_at([80,115],3.56,1.54,4.40);hole_at([80,115],3.53,1.60,1.62);}
    difference(){hole_at([80,115],5.10,.90,2.50);hole_at([80,115],5.07,.96,1.62);}
}
module ssd_screw(){screw([80,115],2.21,4.15,2.0,.55,2.65);}
module wifi(){rect(114,165,2.87,30,22,1.35,.60);}
// Board service-side datum and assembled package envelope. Heights in mm.
PCB_SERVICE_Z=5.10;
SOC_SEATED_H=1.885; // datasheet 1.727..2.043, subject to reflow verification
TIM_H=.18;
PLATE_H=.80;
PLATE_TOP=PCB_SERVICE_Z-SOC_SEATED_H-TIM_H;
PLATE_Z=PLATE_TOP-PLATE_H;
module chip_envelope(x,y,w,d,height,yaw){
    translate([x,y,PCB_SERVICE_Z-height])rotate([0,0,yaw])
        rect(-w/2,-d/2,0,w,d,height,.22);
}
module soc(){chip_envelope(176,155,23.15,23.15,SOC_SEATED_H,135);}
module ram(){ // fitted-height allowance awaiting a qualified 16 GB package
    chip_envelope(195.64911,139.80534,12.4,15,1.50,-45);
    chip_envelope(198.05581,167.71613,12.4,15,1.50,45);
}
// PCB-linked 0402 seating envelopes; height allowance 0.55 mm.
module passives(){for(p=[
    [153.2000,142.0950,0.000],
    [167.2750,116.9000,180.000],
    [167.2750,118.1000,180.000],
    [167.2750,113.9000,180.000],
    [167.2750,115.1000,180.000],
    [167.2750,110.9000,180.000],
    [167.2750,112.1000,180.000],
    [167.2750,107.9000,180.000],
    [167.2750,109.1000,180.000],
    [153.2000,140.8250,0.000],
    [156.0000,147.0000,180.000],
    [156.0000,145.5000,180.000],
    [138.8000,144.6350,180.000],
    [151.8000,143.3500,-90.000],
    [138.8000,142.0950,180.000],
    [185.6000,140.0000,45.000],
    [186.4000,169.5000,-45.000],
    [178.0000,137.0000,45.000],
    [190.0000,150.0000,45.000],
    [194.1000,155.8000,-45.000],
    [182.2000,167.6000,-45.000]
])chip_envelope(p[0],p[1],1.05,.55,.55,p[2]);}
module power_parts(){
    chip_envelope(112.3,140.25,2.15,2.15,0.9,0); // U8
    chip_envelope(118.6,143.3,3.1,3.05,1.5,0); // U9
    chip_envelope(125.2,143.3,3.1,3.05,1.5,0); // U10
    chip_envelope(132.9,143.3,3.1,3.05,1.5,0); // U11
    chip_envelope(114.35,141.55,1.05,0.55,0.65,90); // C31
    chip_envelope(106.3,138.1,3.4,1.8,1.9,90); // C32
    chip_envelope(111.2,143.25,1.05,0.55,0.65,0); // C33
    chip_envelope(115.6,136.6,2.2,1.45,1.55,180); // C34
    chip_envelope(118.7,140.5,1.05,0.55,0.65,0); // C35
    chip_envelope(125.1,146.2,1.05,0.55,0.65,0); // C36
    chip_envelope(132.8,146.25,1.05,0.55,0.65,0); // C37
    chip_envelope(109.1,142.2,1.05,0.55,0.65,90); // R31
    chip_envelope(125.4,140.4,1.05,0.55,0.65,0); // R32
    chip_envelope(121.5,143.9,1.05,0.55,0.65,90); // R33
    chip_envelope(116.4,146.4,1.05,0.55,0.65,0); // R34
    chip_envelope(132.55,140.3,1.05,0.55,0.65,0); // R35
    chip_envelope(168,124.5,1.05,0.55,0.65,0); // R36
}
module clock_parts(){
    chip_envelope(150,133,5.15,5.15,1.05,0); // U5
    chip_envelope(145.45,131.75,1.7,1.3,0.85,0); // Y1
    chip_envelope(140.5,131,1.55,1.55,0.85,0); // U6
    chip_envelope(136,134,3.1,3.05,1.5,0); // U7
    chip_envelope(142.5,131.1,1.66,0.86,0.9,90); // C20
    chip_envelope(140.7,133.3,1.05,0.55,0.55,0); // C21
    chip_envelope(132.8,133.8,1.66,0.86,0.9,90); // C22
    chip_envelope(137.3,137.1,1.66,0.86,0.9,0); // C23
    chip_envelope(145.25,130.22,1.05,0.55,0.55,0); // C24
    chip_envelope(146,133.7,1.05,0.55,0.55,90); // C25
    chip_envelope(144.9,135.9,1.05,0.55,0.55,0); // C26
    chip_envelope(146.45,136.85,1.05,0.55,0.55,0); // C27
    chip_envelope(152.5,136.55,1.05,0.55,0.55,0); // C28
    chip_envelope(155.8,132.95,1.05,0.55,0.55,0); // C29
    chip_envelope(152.4,129.25,1.05,0.55,0.55,0); // C30
    chip_envelope(148,137.7,1.05,0.55,0.55,90); // R20
    chip_envelope(149.25,137.7,1.05,0.55,0.55,90); // R21
    chip_envelope(141,128.6,1.05,0.55,0.55,0); // R22
    chip_envelope(135.8,131.25,1.05,0.55,0.55,0); // R23
    chip_envelope(137.9,131.25,1.05,0.55,0.55,0); // R24
}
module nor(){chip_envelope(146,144,8.25,5.4,2.16,0);}
// Lapped heatpipe seat. The last 18.5 mm of centreline lies inside the shoe.
module lap_outline(r,z,h){hull()for(x=[152,175.5])translate([x,155,z])cylinder(r=r,h=h);}
module spreader(){difference(){
    rect(157,143,PLATE_Z,31,24,PLATE_H,1.20);
    lap_outline(2.35,PLATE_Z-.01,.29);
}}
module pipe_bond(){intersection(){
    lap_outline(2.25,PLATE_Z+.26,.02);
    rect(157,143,PLATE_Z,31,24,PLATE_H,1.20);
}}
module thermal_pad(){rect(169.6,148.6,PLATE_TOP,12.8,12.8,TIM_H,.30);}
module heatpipe(){
    route=[[175.5,155,PLATE_Z-.29],[89,155,PLATE_Z-.29],[75,178,2.22],[66,182,2.60],[25,182,4.2],[16,174,4.2],[16,153,4.2]];
    union(){
        for(i=[0:len(route)-2])hull()for(j=[i,i+1])
            translate(route[j])cylinder(r=2.25,h=.55);}
}
module speakers(){for(x=[3.3,282])rect(x,24,1.2,22.4,52,5.1,3);}
module cover_screws(){for(p=D_HOLES)screw(p,0.52,4.0,2.0,0.48,4.15);}
module interconnects(){
    // Static corridors for replaceable side boards and battery power lead.
    hull(){rect(16.5,186.6,3.08,2,4.9,.28,.6);rect(79,185.0,4.76,2,4.9,.28,.6);}
    hull(){rect(269,163,4.76,2,9,.28,.6);rect(291,163,3.08,2,9,.28,.6);}
    rect(185,91.21,3.54,7,10.35,1.50,.6);
}
module pcb_screws(){
    for(p=MB_H){
        screw(p,2.65,5.55,2.0,.65,2.60);
        difference(){hole_at(p,3.30,1.80,4.90);hole_at(p,3.28,1.85,3.26);}
    }
    for(p=concat(LI_H,RI_H))screw(p,1.36,3.45,2.0,0.64,3.45);
}
// KiCad placement in the chassis datum is baked into the service meshes.
module current_pcba(){
    color([.10,.26,.20]) import("assets/PCBA-mesh-23/board.stl",convexity=12);
    color([.15,.16,.17]) import("assets/PCBA-mesh-23/socket.stl",convexity=10);
    color([.16,.17,.18]) {import("assets/PCBA-mesh-23/soc.stl");import("assets/PCBA-mesh-23/memory.stl");import("assets/PCBA-mesh-23/logic.stl");}
    color([.39,.35,.29]) {import("assets/PCBA-mesh-23/capacitors.stl");import("assets/PCBA-mesh-23/phy_front.stl");}
    color([.22,.24,.24]) import("assets/PCBA-mesh-23/resistors.stl");
    color([.21,.22,.21]) import("assets/PCBA-mesh-30/module.stl");
    color([.53,.42,.32]) import("assets/PCBA-mesh-30/caps.stl");
    color([.53,.42,.32]) import("assets/PCBA-mesh-31/caps.stl");
    color([.17,.18,.18]) import("assets/PCBA-mesh-30/resistors.stl");
    color([.12,.125,.13]) import("assets/PCBA-mesh-29/pmic.stl");
    color([.24,.24,.22]) import("assets/PCBA-mesh-29/choke.stl");
    color([.53,.42,.32]) import("assets/PCBA-mesh-29/caps.stl");
    color([.17,.18,.18]) import("assets/PCBA-mesh-29/resistors.stl");
}
module layout(){color([.75,.53,.17,.76])phy_film();current_pcba();color([.57,.59,.60]){thermal_anchor();thermal_springs();thermal_screws();}color([.62,.64,.66]){ssd_anchor();if(SSD_ANGLE==0 && SSD_WITHDRAW==0)ssd_screw();}color([.52,.54,.55])thermal_pad();color([.22,.23,.24])touch_carrier();color([.48,.49,.5])pcb_screws();
    color([.72,.51,.28])interconnects();
    color([0.16,0.30,0.32])battery();color([0.16,0.35,0.26]){io_left();io_right();}
    color([0.26,0.28,0.31]){fan();duct();speakers();}color([0.27,0.45,0.36]){ssd();wifi();}
    color([0.18,0.19,0.20])battery_latches();
    color([0.67,0.44,0.25]){heatpipe();pipe_bond();spreader();finstack();}color([0.60,0.63,0.65])port_models();
}

// Each graphite service cover fastens to the two existing forward tabs.
// The two moving elbows emerge at the inboard ends through individual soft boots.
module service_caps(){
    difference(){
        union(){family_fascia();
            for(l=lanes)for(x=[l[2]+6,l[1]-6])hole_at([x,PIVOT_Y-4.9],8.80,1.12,3.72);}
        for(l=lanes){
            fixed_key(l,.13);
            for(x=[l[2]+6,l[1]-6])hole_at([x,PIVOT_Y-4.9],8.70,3.4,1.78);
        }
    }
}
module moving_boot(i){
    l=lanes[i]; route=moving_elbow(l);
    // Split sleeve around the moving lead-in; grips the moving termination only.
    path=[for(k=[1:14])route[k]];
    difference(){
        tube(path,l[3]+0.32);
        tube(route,l[3]+0.06);
        for(j=[0:len(path)-2])hull()for(k=[j,j+1])
            translate(path[k]+[-0.16,-0.2,-2.2])cube([0.32,0.4,1.3]);
    }
}

module lower_bezel(){
    rect(1.32,BEZEL_START,.035,W-2.64,PIVOT_Y-7.15-BEZEL_START,.18,.7);
}
BEZEL_START=203.26;
module inner_trim(){lower_bezel();for(s=[0,1])side_transform(s){
    rect(0.65,165.5,-0.25,5.2,43.2,0.32,0.8);
    rect(1.35,204.66,-0.25,59.1,4.94,0.32,0.8);
}}

module back_parts(){
    if(VIEW=="assembly")color([.17,.18,.19]){service_caps();lid_pose()inner_trim();}
    for(s=[0,1])side_transform(s){
        color([.58,.6,.62])bracket_frame()base_leaf();color([.25,.27,.28])bracket_frame(){spindle();shaft_retainer();base_screws();}
        color([.50,.53,.55])lid_pose()screen_frame()lid_rail();
        color([.40,.42,.44])lid_pose()screen_frame(){lid_screws();nutstrip();}
    }
    for(i=[0:1]){
        color([.28,.30,.31])removable_saddle(lanes[i]);
        color([.16,.17,.18]){fixed_collar(lanes[i]);lid_pose(){tail_collar(lanes[i]);moving_boot(i);}}
        color([.46,.48,.49])lid_pose()lid_keepers(lanes[i]);
        color(i==0?[.88,.40,.10]:[.03,.55,.57]){lane_tube(i);lid_pose()lane_tube(i,true);}
        color([.20,.22,.23])if(VIEW=="assembly"){upper_guard_screws(lanes[i]);}
    }
}
// Display service pull is measured parallel to the main PCB. Interface volumes are candidates.
DISPLAY_WITHDRAW=0;
// The STEP exporter includes the definitions and selects one component at a time.
if(PART=="step_component") {}
else if(PART=="interface_fit"){
    color([.12,.29,.22,.48])import("assets/PCBA-mesh-23/board.stl",convexity=12);
    color([.16,.30,.24,.6])wifi();
    connector_study(DISPLAY_WITHDRAW);rf_interface();
    for(i=[0,1]){
        color(i==0?[.68,.28,.10]:[.06,.40,.39])lane_tube(i);
        color([.24,.28,.29]){removable_saddle(lanes[i]);fixed_collar(lanes[i]);}
    }
}
else if(PART=="rf_study") rf_interface();
else if(PART=="edp_study") connector_study(DISPLAY_WITHDRAW);
else if(PART=="saddle_edp") removable_saddle(lanes[0]);
else if(PART=="saddle_rf") removable_saddle(lanes[1]);
else if(PART=="fixed_edp") fixed_collar(lanes[0]);
else if(PART=="fixed_rf") fixed_collar(lanes[1]);
else if(PART=="tail_edp") tail_collar(lanes[0]);
else if(PART=="tail_rf") tail_collar(lanes[1]);
else if(PART=="keeper") keeper_screw([0,0]);
else if(PART=="shaft") bracket_frame()spindle();
else if(PART=="shaft_retainer") bracket_frame()shaft_retainer();
else if(PART=="hinge_fork") bracket_frame()base_leaf();
else if(PART=="phy_film") phy_film();
else if(PART=="pcba") current_pcba();
else if(PART=="service") {color([.25,.27,.30])deck();layout();}
else if(PART=="storage") {ssd();ssd_socket();ssd_anchor();ssd_screw();}
else if(PART=="bottom_cover") cover();
else if(PART=="fascia") service_caps();
else if(PART=="midframe") deck();
else if(PART=="lid") screen_shell();
else if(PART=="slider") privacy_cap();
else if(VIEW=="assembly"){
    color([.21,.23,.24]){deck();cover();}color([.09,.10,.11])feet(); color([.76,.8,.69])light_pipe(); color([.055,.07,.08])lid_pose()camera_window();color([.14,.16,.18])lid_pose()screen_shell();
    color([.05,.075,.095])lid_pose()active_screen();color([.19,.20,.21])lid_pose()antenna_windows();
    color([.12,.13,.14]){keycaps();key_tray();privacy_track();privacy_cap();}
    color([.85,.32,.12])signal_inlay();color([.21,.23,.24])touch_surface();
    layout();color([.43,.44,.45])cover_screws();back_parts();color([.40,.42,.43])service_mark();
}else if(VIEW=="internal"){layout();back_parts();}
else back_parts();
