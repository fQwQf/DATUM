module service_mark(){translate([W/2,30,1.662])rotate([180,0,0])linear_extrude(height=.018)text("DATUM  P15   /   SERVICE  T5   /   6 SCREWS",size=2.1,font="DejaVu Sans",halign="center");}
include <../../shared/cad/DATUM_family.scad>
include <../../shared/cad/DATUM_storage.scad>
SSD_ANGLE=0; SSD_WITHDRAW=0; SSD_SERVICE_BAY=1; // choose 1 or 2; remove cover before lifting
module bay(i){translate([i==1?102:246,106,4.41])rotate([0,0,90])children();}

TOUCH_MOUNT_TOP = 10.64; // upper face of the pressure-pad support
PART = "assembly"; // assembly, bottom_cover, fascia, midframe, lid, slider
// DATUM P15 enclosure / mechanical integration revision 27. Units in mm.
// SHOW_CONTEXT adds visual stand-ins for purchased assemblies.
// Set PRIVACY_ON = false to inspect the other stop.
SHOW_CONTEXT = true;
VIEW = "assembly"; // assembly, service, section, internal, bottom, exploded
SHOW_HARNESSES = true;
SHOW_LID = true;
PRIVACY_ON = true;
LID_OPEN_ANGLE = 105;
W = 348; D = 238; H_BASE = 12.2; H_LID = 5.6;
WALL = 1.8; R_CORNER = 4;
KB_W = 292; KB_D = 106; KB_Y = 106;
TP_W = 130.9; TP_D = 82.9; TP_Y = 14;
SW_W = 26; SW_D = 7.2;
SW_X = W-46; SW_Y = D-19-SW_D/2;
SW_GAP = 0.25; SW_TRAVEL = 3.2;
CAP_W = SW_W-2*SW_GAP-SW_TRAVEL; CAP_D = SW_D-2*SW_GAP;
PIVOT_Y = D-3.65; PIVOT_Z = H_BASE+0.45;
LID_D = PIVOT_Y-4.05;
HINGE_LEN = 42; HINGE_R = 3.55;
HINGE_X = [23, W-23-HINGE_LEN];
$fn = 40;
module rounded_rect(w, d, h, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=h);
        translate([w-r, r, 0]) cylinder(r=r, h=h);
        translate([r, d-r, 0]) cylinder(r=r, h=h);
        translate([w-r, d-r, 0]) cylinder(r=r, h=h);
    }
}

module side_port(y,z,w,h,r,run=6){
    translate([-1,y-w/2,z-h/2])multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        rounded_rect(w,h,run,r);
}
module hdmi_open(y,z,run=7){
    translate([-1,y,z])yz_extrude(0,run,[[-7.5,-0.75],[-5.75,-2.45],[5.75,-2.45],[7.5,-0.75],[7.5,2.45],[-7.5,2.45]]);
}
module port_cutouts(){
    side_port(196,7.1,9.2,3.5,1.65);side_port(178,7.1,9.2,3.5,1.65);
    hdmi_open(154,7.05);side_port(130,7.05,14.4,5.8,.62);
    side_transform(1){
        side_port(196,7.1,9.2,3.5,1.65);side_port(174,7.05,14.4,5.8,.62);
        side_port(146,6.5,25.3,2.8,.65);side_port(124,6.95,4.3,4.3,2.12);
    }
}


module base_chassis() {
    difference() {
        translate([0,0,2.85])rounded_rect(W, D, H_BASE-2.85, R_CORNER);

        // Internal cavity for Mainboard (rear) + 88Wh Battery (front)
        translate([WALL, WALL, 2.82])
            rounded_rect(W - 2*WALL, D - 2*WALL, H_BASE - 2.82 - 1.6, R_CORNER - 1.0);

        // C-Deck Keyboard Well (1.5mm+ travel scissor mechanism recess)
        translate([(W - KB_W)/2, KB_Y, H_BASE - 2.2])
            rounded_rect(KB_W, KB_D, 3.0, 2.0);

        // C-Deck Large Haptic Glass Trackpad Recess
        translate([(W - TP_W)/2, TP_Y, H_BASE - 2.05])
            rounded_rect(TP_W, TP_D, 2.6, 2.0);


        translate([SW_X,SW_Y,H_BASE-1.45])
            rounded_rect(SW_W, SW_D, 2.0, 1.3);
        for (x = HINGE_X)
            axial_barrel(x-0.30, HINGE_LEN+0.6, HINGE_R+1.0);
        port_cutouts();
        rear_outlets();
    }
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

module axial_barrel(x, length, radius) {
    translate([x,PIVOT_Y,PIVOT_Z]) rotate([0,90,0])
        cylinder(r=radius,h=length,$fn=64);
}
module lid_pose() {
    translate([0,PIVOT_Y,PIVOT_Z]) rotate([-LID_OPEN_ANGLE,0,0])
        translate([0,-PIVOT_Y,0]) children();
}
module display_lid() {
    difference() {
        datum_lid_blank();
        translate([5.5,8.5,-0.5]) cube([W-11,D-22.5,2.2]);
        for (x=HINGE_X)
            translate([x-0.35,PIVOT_Y-3.4,-0.1])
                cube([HINGE_LEN+0.7,7,H_LID+0.2]);
    }
}

// Context inserts illustrate scale and appearance; these are not vendor parts.
// Drawing limit for a prospective 15.6-inch procurement package; units mm.
PANEL_W=340.20; PANEL_D=215.40; PANEL_Z=0.68; PANEL_T=2.50; PANEL_Y=4.85;
AA_W=15.6*25.4*16/sqrt(356); AA_D=AA_W*10/16; AA_Y=7.20;
module panel_limit(clear=0){
    // Square envelope includes the supplier's glass/backlight frame corners.
    translate([(W-PANEL_W)/2-clear,PANEL_Y-clear,PANEL_Z-clear])
        cube([PANEL_W+2*clear,PANEL_D+2*clear,PANEL_T+2*clear]);
}
module glass(){rect((W-AA_W)/2,AA_Y,PANEL_Z-.006,AA_W,AA_D,.04,.35);}
module panel_body(){difference(){panel_limit();rect((W-AA_W)/2,AA_Y,PANEL_Z-.02,AA_W,AA_D,.06,.35);}}
module touch_surface() {
    translate([(W-TP_W)/2+0.45,TP_Y+0.45,H_BASE-1.18])
        rounded_rect(TP_W-0.9,TP_D-0.9,1.05,1.6);
}
module key_tray(){difference(){rect((W-KB_W)/2+0.2,KB_Y+0.2,H_BASE-2.1,KB_W-.4,KB_D-.4,.85,1.8);for(k=KEYS)rect(k[0]-.22,k[1]-.22,H_BASE-2.2,k[2]+.44,k[3]+.44,1.2,1.45);}}
// x, y, cap width, cap depth, legend
KEYS = [
    [31, 199.5, 21.733, 10.1, "Esc"],
    [54.833, 199.5, 17.761, 10.1, "F1"],
    [74.694, 199.5, 17.761, 10.1, "F2"],
    [94.556, 199.5, 17.761, 10.1, "F3"],
    [114.417, 199.5, 17.761, 10.1, "F4"],
    [134.278, 199.5, 17.761, 10.1, "F5"],
    [154.139, 199.5, 17.761, 10.1, "F6"],
    [174.0, 199.5, 17.761, 10.1, "F7"],
    [193.861, 199.5, 17.761, 10.1, "F8"],
    [213.722, 199.5, 17.761, 10.1, "F9"],
    [233.583, 199.5, 17.761, 10.1, "F10"],
    [253.444, 199.5, 17.761, 10.1, "F11"],
    [273.306, 199.5, 17.761, 10.1, "F12"],
    [293.167, 199.5, 21.733, 10.1, "Del"],
    [31, 182, 16.967, 15.3, "`"],
    [50.067, 182, 16.967, 15.3, "1"],
    [69.133, 182, 16.967, 15.3, "2"],
    [88.2, 182, 16.967, 15.3, "3"],
    [107.267, 182, 16.967, 15.3, "4"],
    [126.333, 182, 16.967, 15.3, "5"],
    [145.4, 182, 16.967, 15.3, "6"],
    [164.467, 182, 16.967, 15.3, "7"],
    [183.533, 182, 16.967, 15.3, "8"],
    [202.6, 182, 16.967, 15.3, "9"],
    [221.667, 182, 16.967, 15.3, "0"],
    [240.733, 182, 16.967, 15.3, "-"],
    [259.8, 182, 16.967, 15.3, "="],
    [278.867, 182, 36.033, 15.3, "Backspace"],
    [31, 164, 26.5, 15.3, "Tab"],
    [59.6, 164, 16.967, 15.3, "Q"],
    [78.667, 164, 16.967, 15.3, "W"],
    [97.733, 164, 16.967, 15.3, "E"],
    [116.8, 164, 16.967, 15.3, "R"],
    [135.867, 164, 16.967, 15.3, "T"],
    [154.933, 164, 16.967, 15.3, "Y"],
    [174.0, 164, 16.967, 15.3, "U"],
    [193.067, 164, 16.967, 15.3, "I"],
    [212.133, 164, 16.967, 15.3, "O"],
    [231.2, 164, 16.967, 15.3, "P"],
    [250.267, 164, 16.967, 15.3, "["],
    [269.333, 164, 16.967, 15.3, "]"],
    [288.4, 164, 26.5, 15.3, "\\"],
    [31, 146, 31.267, 15.3, "Caps"],
    [64.367, 146, 16.967, 15.3, "A"],
    [83.433, 146, 16.967, 15.3, "S"],
    [102.5, 146, 16.967, 15.3, "D"],
    [121.567, 146, 16.967, 15.3, "F"],
    [140.633, 146, 16.967, 15.3, "G"],
    [159.7, 146, 16.967, 15.3, "H"],
    [178.767, 146, 16.967, 15.3, "J"],
    [197.833, 146, 16.967, 15.3, "K"],
    [216.9, 146, 16.967, 15.3, "L"],
    [235.967, 146, 16.967, 15.3, ";"],
    [255.033, 146, 16.967, 15.3, "'"],
    [274.1, 146, 40.8, 15.3, "Enter"],
    [31, 128, 28.7, 15.3, "Shift"],
    [61.8, 128, 16.967, 15.3, "Z"],
    [80.867, 128, 16.967, 15.3, "X"],
    [99.933, 128, 16.967, 15.3, "C"],
    [119.0, 128, 16.967, 15.3, "V"],
    [138.067, 128, 16.967, 15.3, "B"],
    [157.133, 128, 16.967, 15.3, "N"],
    [176.2, 128, 16.967, 15.3, "M"],
    [195.267, 128, 16.967, 15.3, ","],
    [214.333, 128, 16.967, 15.3, "."],
    [233.4, 128, 16.967, 15.3, "/"],
    [278.867, 128, 16.967, 15.3, "↑"],
    [297.933, 128, 16.967, 15.3, "End"],
    [31, 110, 20.78, 15.3, "Ctrl"],
    [53.88, 110, 16.967, 15.3, "Fn"],
    [72.947, 110, 21.733, 15.3, "Super"],
    [96.78, 110, 19.827, 15.3, "Alt"],
    [118.707, 110, 94.187, 15.3, ""],
    [214.993, 110, 18.873, 15.3, "Alt"],
    [235.967, 110, 21.733, 15.3, "Ctrl"],
    [259.8, 110, 16.967, 15.3, "←"],
    [278.867, 110, 16.967, 15.3, "↓"],
    [297.933, 110, 16.967, 15.3, "→"],
    [252.367, 128, 24.5, 15.3, "Shift"]
];

module keycaps() {
    for (k=KEYS) translate([k[0],k[1],H_BASE-1.23])
        hull() {
            rounded_rect(k[2],k[3],0.16,1.45);
            translate([0.58,0.58,1.48])
                rounded_rect(k[2]-1.16,k[3]-1.16,0.06,1.1);
        }
}

// P15 Rev 3. Fastener solids are nominal envelopes without helical threads.
// The friction cartridge is a purchased-part envelope, not a torque specification.
function mirror_x(p,side) = side==0 ? p : [W-p[0],p[1]];
base_holes=[[27,217],[61,217],[44,226.5]];
lid_holes=[[2.12,191],[2.12,213],[45,227.3]];
module side_transform(side) { if(side==0) children(); else translate([W,0,0]) mirror([1,0,0]) children(); }
module hole_at(p,z,h,d) { translate([p[0],p[1],z]) cylinder(h=h,d=d,$fn=28); }
module rect(x,y,z,w,d,h,r=1) { translate([x,y,z]) rounded_rect(w,d,h,r); }
module web(x1,x2) {
    hull() {
        translate([x1,229,6.0]) cube([x2-x1,3,1.5]);
        translate([x1,PIVOT_Y,PIVOT_Z]) rotate([0,90,0]) cylinder(h=x2-x1,r=3.55);
    }
}
module base_leaf() {
    difference() {
        union(){
            rect(23,213.6,6.0,42,18.5,1.5);
            for (x=[23,60]) web(x,x+5);
        }
        for (p=base_holes) hole_at(p,5.5,4,2.65);
        axial_barrel(22,44,1.88);
        shaft_hex(22.95,.82,5.74);
        axial_barrel(64.18,.87,2.60);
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
// Inboard screw seats on the pin, leaving axial running clearance for the fixed fork.
module shaft_hex(x,length,diameter){
    translate([x,PIVOT_Y,PIVOT_Z])rotate([0,90,0])cylinder(d=diameter,h=length,$fn=6);
}
module spindle(){
    difference(){
        union(){shaft_hex(23,.68,5.50);axial_barrel(23.67,40.67,1.85);}
        axial_barrel(61.79,2.60,.625);
    }
}
module shaft_retainer(){
    difference(){
        union(){axial_barrel(62.34,2.01,.78);axial_barrel(64.34,.64,2.40);}
        translate([64.64,PIVOT_Y-1.55,PIVOT_Z-.23])cube([.45,3.10,.46]);
    }
}
module rotor_local() {
    difference() {
        union() {
            translate([28.45,PIVOT_Y,0]) rotate([0,90,0]) union(){
                cylinder(h=.48,r1=HINGE_R-.48,r2=HINGE_R);
                translate([0,0,.48])cylinder(h=30.14,r=HINGE_R);
                translate([0,0,30.62])cylinder(h=.48,r1=HINGE_R,r2=HINGE_R-.48);
            }
            // A full-width web is continuous from the sleeve to the steel lid rail.
            hull(){rect(29.1,225.6,1.80,29.8,3.5,1.3);
                   rect(29.1,PIVOT_Y-1.3,0.4,29.8,1.7,1.3);}
        }
        translate([27,PIVOT_Y,0]) rotate([0,90,0]) cylinder(h=34,r=1.91);
    }
}
// Formed step puts the wider flange behind the optical module.
module rail_metal(){
    union(){
        rect(.72,186,1.80,2.84,42.8,1.30,.35);
        rect(1.4,225.1,1.80,58.4,4.3,1.30);
        rect(3.34,186,1.80,.22,40.6,2.64,.08);
        rect(3.34,186,3.42,5.46,40.6,1.02,.25);
    }
}
module rail_blank(){difference(){rail_metal();
    for(p=[lid_holes[0],lid_holes[1]])translate([p[0]-2.15,p[1]-2.66,3.08])cube([4.75,5.32,2.0]);
}}
module lid_rail(){
    difference(){union(){rail_blank();rotor_local();} for(p=lid_holes)hole_at(p,1.65,1.8,2.18);}
}
module screw(p,z,head,shaft,head_h,shank_h) {
    hole_at(p,z,head_h,head);
    hole_at(p,z+head_h,shank_h,shaft);
}
module base_screws(){for(p=base_holes)screw(p,4.65,4.65,2.45,1.35,4.15);}
module lid_screws(){
    for(p=[lid_holes[0],lid_holes[1]]) difference(){
        screw(p,.60,3.10,1.95,1.2,2.85);
        translate([p[0]-.85,p[1]-.19,.57])cube([1.70,.38,.35]);
    }
    screw(lid_holes[2],.60,3.65,1.95,1.20,2.85);
}
module side_key(p,clear=0){
    // Two-stage captive steel nut, outer edge flat, across the remaining strip of lid.
    difference(){
        union(){
            hole_at(p,3.12,.48,2.38+2*clear);
            rect(.78-clear,p[1]-1.95-clear,3.58,3.66+2*clear,3.90+2*clear,1.20,.28);
        }
        if(clear==0)hole_at(p,3.02,1.90,1.58);
    }
}
module key_slot(p){
    // Insert normally in widened pocket, then slide 5.25 toward the hinge.
    xx=.69;wy=4.01;
    rect(xx,p[1]-5.25-wy/2,-.12,3.84,wy,4.99,.24);
    rect(xx,p[1]-5.25-wy/2,3.53,3.84,wy+5.25,1.34,.24);
    hull()for(d=[0,-5.25])hole_at([p[0],p[1]+d],-.12,3.70,2.54);
}
module nutstrip(){
    for(p=[lid_holes[0],lid_holes[1]])side_key(p);
    p=lid_holes[2];
    difference(){union(){hole_at(p,3.10,.45,3.1);translate([p[0],p[1],3.51])cylinder(d=4.2,h=1.24,$fn=6);}hole_at(p,3.05,1.8,1.58);}
}
// Lanes are [base entry X, straight span start X, span end X, outer bundle radius].
// Board registration for this study: board (x,y) maps to chassis (40+x,214-y).
lanes=[[234,232,182,1.50],[166,152,102,1.35]];
function bezier(p,t)=pow(1-t,3)*p[0]+3*pow(1-t,2)*t*p[1]+3*(1-t)*t*t*p[2]+t*t*t*p[3];
function curve(p,n=20)=[for(i=[0:n])bezier(p,i/n)];
// The 50 mm torsion channels sit between the inner faces of the two cooling ducts.
function smooth01(t)=let(u=max(0,min(1,t)))u*u*(3-2*u);
function quartic(p,t)=(1-t)*bezier([p[0],p[1],p[2],p[3]],t)+t*bezier([p[1],p[2],p[3],p[4]],t);
function edp_feed(t)=let(q=quartic([[234,206],[234,218.52],[248.52,215.21],
    [245.85,PIVOT_Y],[232,PIVOT_Y]],t))
    [q[0],q[1],4.60+(PIVOT_Z-4.60)*smooth01((q[1]-214)/(PIVOT_Y-214))];
function fixed_elbow(l)=l[0]==166 ?
    concat(curve([[132,178,4.60],[132,197,4.60],[166,199,4.60],[166,217.7,4.60]],40),
      [for(k=[1:32])bezier([[166,217.7,4.60],[166,226.7,4.60],
      [162,PIVOT_Y,PIVOT_Z],[152,PIVOT_Y,PIVOT_Z]],k/32)]) :
    [for(k=[0:48])edp_feed(k/48)];
function moving_elbow(l)=curve([[l[2],PIVOT_Y,0],[l[2]-7.50,PIVOT_Y,0],
                                [l[2]-10,PIVOT_Y-3.71,3.37],[l[2]-10,PIVOT_Y-8.30,3.37]]);
function base_route(i)=let(l=lanes[i])concat(i==1?[[132,159.0,4.60]]:[],
    fixed_elbow(l),[[l[2],PIVOT_Y,PIVOT_Z]]);
function lid_route(i)=let(l=lanes[i])concat(moving_elbow(l),[[l[2]-10,221.45,3.37]]);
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

// Each 50 mm torsion span stays on the pivot axis. Its end elbows follow different bodies.
EDP_X=218; EDP_Y=175;
function smooth_unit(u)=u*u*(3-2*u);
function lerp(a,b,u)=a+(b-a)*u;
// Two tangent circular arcs in plan. With the back cover off the lead relaxes outward
// into the open service volume, while both board and trunk end tangents remain fixed.
function fan_station(t,pull=0,bow=0)=let(y0=EDP_Y+5.60+pull,dy=206-y0,dx=234-EDP_X,
    rad=(dy*dy+dx*dx)/(4*dx),theta=2*atan(dx/dy),k=min(t,1-t),ang=2*k*theta,u=smooth_unit(t),
    arcx=rad*(1-cos(ang)),arcy=rad*sin(ang),wave=k<.25?8*k*k:1-8*pow(.5-k,2))
    [EDP_X+(t<.5?arcx:dx-arcx),y0+(t<.5?arcy:dy-arcy),lerp(5.785,4.60,u)-bow*wave,
     lerp(9.935,1.50,u),lerp(.185,1.50,u)];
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
    translate([EDP_X-13.125,EDP_Y-2.50,5.32])cube([26.25,3.95,1]);
}
module display_plug_envelope(pull=0){
    // Conservative bounding sections of the vendor 40-position plug, stub and pull-tab.
    translate([EDP_X,EDP_Y+pull,0])union(){
        translate([-14.03,-3.91,5.315])cube([28.06,9.52,1.020]);
        translate([-11.51,-8.51,5.695])cube([23.02,4.62,.300]);
        translate([-5.47,-17.47,5.735])cube([10.94,8.98,.218]);
    }
}
// The two candidate MHF 4 plugs mate normally to the underside of the Wi-Fi module.
// The branches stay below it until clear of its rear edge. Both coaxial paths use Ø0.81.
function rf_x(i)=i==0?125.6:138.6;
function rf_y()=142.5;
function rf_branch_path(i)=[for(k=[0:50])let(t=k/50,y=lerp(rf_y()+5.55,159.0,t),
    rise=smooth_unit(min(1,max(0,(y-148.05)/10.95))))
    [lerp(rf_x(i),i==0?131.51:132.49,smooth_unit(t)),y,lerp(4.685,4.60,rise)]];
module rf_branches(){for(i=[0,1])tube(rf_branch_path(i),.405,28);}
module rf_plugs(){for(i=[0,1])translate([rf_x(i)-1.052,rf_y()-.968,4.158])cube([2.104,6.52,.934]);}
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
module stock_shell_base(){
    difference(){
        base_chassis();
        for(l=lanes){
            // Fixed and moving lead-ins have a shared open service recess.
            translate([l[2]-15.5,PIVOT_Y-7.1,8.0])cube([l[0]+2.2-(l[2]-15.5),12,12]);
            tube(fixed_elbow(l),l[3]+0.55);
        }
        for(side=[0,1])side_transform(side)translate([28.1,PIVOT_Y-1.5,7.7])cube([31.8,8,7]);
        for(side=[0,1])side_transform(side) for(x=[23,60]) hull(){
            translate([x-0.35,228.8,5.8])cube([5.7,3.6,1.5]);
            axial_barrel(x-0.35,5.7,4.55);
        }
    }
    for(side=[0,1])side_transform(side)frame_lands();
    for(l=lanes)deck_tongues(l);
}
module deck_tongues(l){
    for(x=[l[2]+6,l[1]-6])difference(){
        rect(x-2.70,PIVOT_Y-12.85,PIVOT_Z-2.15,5.40,9.85,1.15,.55);
        hole_at([x,PIVOT_Y-4.9],PIVOT_Z-2.25,1.35,1.78);
    }
}
module base_release(l,i){
    path=base_route(i);
    for(j=[0:len(path)-2])hull()for(k=[j,j+1]){
        translate(path[k])sphere(r=l[3]+.23,$fn=24);
        translate([path[k][0],path[k][1],-.45])cylinder(r=l[3]+.23,h=.1,$fn=24);
    }
    hull(){fixed_key(l,.13);translate([0,0,-14])fixed_key(l,.13);}
    translate([l[2]+1.8,PIVOT_Y-7.03,-.5])cube([l[1]-l[2]-3.6,10.5,PIVOT_Z+.51]);
}
module shell_base(){difference(){stock_shell_base();front_thumb_cut();fascia_deck_seat();light_pipe(true);
    for(i=[0,1])base_release(lanes[i],i);
}}
module removable_saddle(l){
    difference(){
        union(){guard(l);
          for(x=[l[2]+6,l[1]-6])rect(x-2.70,PIVOT_Y-6.9,PIVOT_Z-4.95,5.40,4.55,2.19,.40);}
        for(x=[l[2]+6,l[1]-6]){
          translate([x-2.85,PIVOT_Y-9.30,PIVOT_Z-2.15])cube([5.70,6.44,2.35]);
          hole_at([x,PIVOT_Y-4.9],PIVOT_Z-5.05,5.15,1.25);
        }
    }
}
// The back of the active-area mockup is a packaging datum. Retain the
// two lower-bezel clamp islands and the closed perimeter around the pocket.
module backlight_recess(){
    translate([(W-PANEL_W)/2-.24,PANEL_Y-.24,-.16])cube([PANEL_W+.48,PANEL_D+.48,3.59]);
    // Rear skin retains the previous 1.05 mm central thickness. The optical module
    // rests on the perimeter ledge. Two shallower longitudinal ribs clear its back.
    difference(){
        rect(10.0,8.32,3.40,W-20.0,208.8,1.15,4.0);
        for(x=[W*.35,W*.65])rect(x-1,7.7,4.18,2.0,210,.50,.6);
    }
}
module rail_pocket(){
    rect(.55,185.82,-.15,3.17,43.22,3.31,.30);
    rect(3.17,185.82,-.15,.56,41.0,4.74,.07);
    difference(){
        rect(3.17,185.82,-.15,5.80,41.00,4.73,.22);
        for(p=[lid_holes[0],lid_holes[1]])translate([.1,p[1]-2.50,-.19])cube([4.54,5.00,4.8]);
    }
    for(p=[lid_holes[0],lid_holes[1]]){key_slot(p);hole_at(p,-.15,2.0,3.24);}
}
module stock_shell_lid(){
    difference(){
        display_lid();
        backlight_recess();
        for(side=[0,1])side_transform(side) {
            rail_pocket();
            rect(1.15,224.85,-0.1,59.0,4.85,3.25);
            for(p=[lid_holes[2]]){hole_at(p,3.07,0.5,3.15);translate([p[0],p[1],3.50])cylinder(d=4.26,h=1.27,$fn=6);}
            translate([28.1,228,-0.1])cube([31.8,11,4.9]);
        }
        for(l=lanes) {
            // Open the lid-side cable trench toward the removable display assembly.
            translate([l[2]-12.1,221.15,-0.15])cube([4.2,6.10,3.85]);
            lid_clamp_pocket(l);
            opening=concat(moving_elbow(l),[[l[2]-10,221.25,3.37]]);
            for(j=[0:len(opening)-2])hull()for(k=[j,j+1]){
                translate(opening[k])sphere(r=l[3]+(k<=17?.42:.20),$fn=32);
                translate([opening[k][0],opening[k][1],-.65])
                    cylinder(r=l[3]+(k<=17?.42:.20),h=.1,$fn=32);
            }
            translate([l[1]-1,PIVOT_Y-5.5,-0.1])cube([12,7,0.65]);
            // Clearance for fixed guide lugs in the closed position.
            translate([l[2]+1,PIVOT_Y-7.25,-0.1])cube([l[1]-l[2]-2,9,2.28]);
        }
    }
}
module shell_lid(){difference(){stock_shell_lid();camera_holes();fascia_lid_relief();panel_seat();
    rect(1.26,BEZEL_START-.04,-.03,W-2.52,PIVOT_Y-7.13-BEZEL_START+.04,.26,.72);}}
module fascia_fastener(p){
    difference(){
        union(){hole_at(p,PIVOT_Z+1.2,.60,2.70);hole_at(p,PIVOT_Z-4.80,6.01,1.56);}
        translate([p[0]-.88,p[1]-.16,PIVOT_Z+1.55])cube([1.76,.32,.30]);
    }
}
module upper_guard_screws(l){for(x=[l[2]+6,l[1]-6])fascia_fastener([x,PIVOT_Y-4.9]);}
// P15-17. Keyed stationary ferrule and open radial socket, dimensions in mm.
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
// Display end. The overmould has a bottom bridge, two side ears and an open crown.
function tail_profile()=[[-3.68,-.43],[-1.99,-.43],[-1.71,-1.12],[-.85,-1.89],
                         [.85,-1.89],[1.71,-1.12],[1.99,-.43],[3.68,-.43],
                         [3.68,.48],[1.94,.48],[1.78,.98],[-1.78,.98],
                         [-1.94,.48],[-3.68,.48]];
module tail_blank(l){
    translate([l[2]-10,225.95,3.45])rotate([90,0,0])linear_extrude(4.4)polygon(tail_profile());
}
module tail_collar(l){
    difference(){tail_blank(l);
        // Clear the panel. The full underside bridge starts behind the glass edge.
        translate([l[2]-15,221.40,-.10])cube([10,3.65,2.29]);
        translate([l[2]-10,221.45,3.37])rotate([-90,0,0])cylinder(h=4.6,r=l[3],$fn=64);}
}
function keeper_pos(l,side)=[l[2]-10+side*5.0,223.75];
module lid_clamp_pocket(l){
    x=l[2]-10;
    // Open from the panel side. Lands for the heads are independent of the soft ears.
    rect(x-2.14,221.41,-.15,4.28,4.68,4.73,.12);
    rect(x-3.82,221.41,-.15,7.64,4.68,4.22,.12);
    for(side=[-1,1]){
        p=keeper_pos(l,side);
        hole_at(p,-.15,3.03,4.32);
        hole_at(p,2.86,2.23,1.25); // flat-bottom thread pilot, blind
    }
}
module keeper_screw(p){
    difference(){
        union(){hole_at(p,2.18,.70,4.20);hole_at(p,2.87,2.01,1.56);}
        translate([p[0]-1.45,p[1]-.23,2.16])cube([2.90,.46,.36]);
    }
}
module lid_keepers(l){for(side=[-1,1])keeper_screw(keeper_pos(l,side));}
C_FRAME=[0.27,0.31,0.34]; STEEL=[0.55,0.59,0.62]; DARK=[0.16,0.18,0.20];
function cable_color(i)=i==0?[0.92,0.48,0.13]:[0.10,0.64,0.66];

// One graphite fascia attaches at four points across the two cable channels.
// The two moving elbows emerge at the inboard ends through individual soft boots.
module service_caps(){
    difference(){
        union(){family_fascia(0.66);
            for(l=lanes)for(x=[l[2]+6,l[1]-6])hole_at([x,PIVOT_Y-4.9],PIVOT_Z-1.00,1.12,3.72);}
        for(l=lanes){
            fixed_key(l,.13);
            for(x=[l[2]+6,l[1]-6])hole_at([x,PIVOT_Y-4.9],PIVOT_Z-1.10,3.4,1.78);
        }
    }
}

module moving_boot(i){
    l=lanes[i]; route=moving_elbow(l);
    // Split sleeve around the moving lead-in; grips the moving termination only.
    path=[for(k=[1:16])route[k]];
    difference(){
        tube(path,l[3]+0.32);
        tube(route,l[3]+0.06);
        for(j=[0:len(path)-2])hull()for(k=[j,j+1])
            translate(path[k]+[-0.16,-0.2,-2.2])cube([0.32,0.4,1.3]);
    }
}

// Internal Z datum is inherited from Rev 03. Output is lowered by 0.45 mm
// so the four elastomer foot faces define height zero in the assembly.
D_HOLES=[[10,12],[W-10,12],[10,104],[W-10,104],[11,224],[W-11,224]];
module intake_pattern(){
    // Overall field 236 x 34; a central 3 mm bridge keeps the slats connected.
    for(i=[0:58])for(y=[175,193.5]){
        near_screw=len(search(i,[9,10,28,29,30,48,49]))>0;
        length=y>190 && near_screw ? 9.0 : 15.5;
        rect(56+i*(233.6/58),y,.8,2.4,length,2.4,1.15);
    }
}
module rear_outlets(){
    for(s=[0,1])side_transform(s)for(i=[0:6])
        translate([72+i*3.6,D-3.2,4.05])cube([2.55,4.4,3.5]);
}
module pad_housings(depth=0){
    for(x=[24,W-65])for(y=[10,222])
        rect(x-depth,y-depth,1.60,41+2*depth,5.2+2*depth,.42,2.55);
}
MB_H=[[95,206],[174,208],[253,206],[48,110],[200,108],[300,110]];
IO_H=[[19,122],[19,206],[W-19,122],[W-19,206]];
module board_supports(){
    rect(29.8,108,9.04,288.4,102.9,.28,1.4);
    for(x=[45,171,302])for(y=[105.7,210.6]){
        rect(x,y,9.04,4.6,3.1,.28,.55);
        rect(x,y<110?105.55:212.12,9.04,4.6,.78,1.81,.25);
    }
    for(p=concat(MB_H,IO_H))difference(){
        io=p[0]<28 || p[0]>320; top=io?4.35:7.55;
        hole_at(p,top, (io?10.78:9.22)-top,4.55);hole_at(p,top-.01,3.25,1.65);
    }
}
module pcb_screws(){
    for(p=concat(MB_H,IO_H)){ z=p[0]<28||p[0]>320?3.35:6.35; screw(p,z-.58,3.65,2.0,.58,z<4?3.2:2.45); }
}
module storage_form(x,z){
    hull(){
        rect(x+2,104,z,24,83.5,.0001,2.0);
        rect(x,102,z+.65-.0001,28,87.5,.0001,4.0);
    }
}
module cover(){
    difference(){
        union(){
            translate([1.10,1.10,1.65])rounded_rect(W-2.20,D-2.20,.13,2.9);
            hull(){
                translate([1.10,1.10,1.7799])rounded_rect(W-2.20,D-2.20,.0001,2.9);
                translate([.1,.1,2.66])rounded_rect(W-.2,D-.2,.0001,3.9);
            }
            translate([.1,.1,2.66])rounded_rect(W-.2,D-.2,.19,3.9);
            for(x=[88,232])storage_form(x,1.00);
        }
        for(x=[88,232]){storage_form(x,2.20);rect(x,102,2.849,28,87.5,.40,4.0);}
        intake_pattern();pad_housings(.10);for(p=concat(MB_H,IO_H))hole_at(p,2.4,.60,4.35);
        for(p=D_HOLES){hole_at(p,1.52,1.6,2.7);hole_at(p,1.50,.87,4.9);}
    }

}
module feet(){
    for(x=[24,W-65])for(y=[10,222])
        hull(){rect(x+.26,y+.26,.45,40.48,4.68,.20,2.32);
               rect(x,y,1.67,41,5.2,.33,2.55);}
}
module retainers(){for(p=D_HOLES)difference(){hole_at(p,2.85,.35,4.5);hole_at(p,2.80,.45,2.10);}}
module star_drive(p){
    translate([p[0],p[1],1.67])linear_extrude(height=.37)
        polygon([for(i=[0:59])let(a=i*6,r=0.62+0.14*cos(6*a))[r*cos(a),r*sin(a)]]);
}
module cover_screws(release=0){
    for(p=D_HOLES)translate([0,0,-release])difference(){
        union(){hole_at(p,1.75,.60,4.56);hole_at(p,2.34,4.07,1.56);hole_at(p,6.4,2.60,2.46);}
        star_drive(p);
    }
}
module cover_bosses(){
    for(p=D_HOLES)difference(){
        hull(){hole_at(p,3.52,7.25,5.7);
            hole_at([p[0]<W/2?1.65:W-1.65,p[1]],9.85,.94,2.2);}
        hole_at(p,3.48,3.38,3.00);hole_at(p,6.84,2.7,2.05);
    }
}
// Removable sheet bezel. Coined screw seats keep the black heads flush.
BEZEL_START=217.46;
BZ=.16; BT=.32; PANEL_SCREWS=[[53,2.58],[W-53,2.58],[2.06,64],[W-2.06,64],
    [2.06,151],[W-2.06,151],[62,222.80],[W-62,222.80]];
module panel_frame_shape(z,h){rect(.62,.60,z,W-1.24,226.62,h,3.2);}
module screw_cone(p,z,d1,d2,h){
    translate([p[0],p[1],z])cylinder(d1=d1,d2=d2,h=h,$fn=40);
}
module panel_frame(){
    difference(){
        union(){
            panel_frame_shape(BZ,BT);
            for(p=PANEL_SCREWS)screw_cone(p,BZ+BT-.02,3.02,1.88,.57);
        }
        // Oversize opening is clear of all pixels, with an opaque inactive surround.
        rect((W-AA_W)/2-.50,AA_Y-.50,BZ-.1,AA_W+1.00,AA_D+1.00,1.15,.30);
        for(p=PANEL_SCREWS){
            screw_cone(p,BZ-.005,2.61,1.47,.57);
            hole_at(p,BZ+.53,.65,1.47);
        }
        camera_holes();
    }
}
module panel_fasteners(){
    for(p=PANEL_SCREWS)difference(){
        union(){screw_cone(p,BZ+.01,2.54,1.38,.58);hole_at(p,BZ+.57,2.12,1.38);}
        translate([p[0]-.63,p[1]-.155,BZ])cube([1.26,.31,.22]);
    }
}
module panel_seat(){
    difference(){
        rect(.52,.50,-.22,W-1.04,226.82,BZ+BT+.25,3.10);
        for(p=PANEL_SCREWS)hole_at(p,BZ+BT,.12,3.66);
    }
    for(p=PANEL_SCREWS){
        screw_cone(p,BZ+.15,3.48,1.64,.92);
        hole_at(p,.78,2.22,1.16);
    }
}
module panel_pad_pattern(z,h){
    // Each pad contacts the proposed inactive border, never the pixel area.
    for(s=[0,1])side_transform(s){
        for(y=[24,104,161])rect(4.12,y,z,1.12,17,h,.36);
        for(x=[50,116])for(y=[5.21,218.24])rect(x,y,z,16,1.10,h,.34);
    }
}
module panel_pads_front(){panel_pad_pattern(BZ+BT,PANEL_Z-(BZ+BT));}
module panel_pads_back(){panel_pad_pattern(PANEL_Z+PANEL_T,3.43-PANEL_Z-PANEL_T);}
module edge_pads(){
    // Compressed 0.24 mm edge pads contact the frame wall at the glass edge.
    for(s=[0,1])side_transform(s){
        for(y=[38,126])translate([(W-PANEL_W)/2-.24,y,1.90])cube([.24,8,1.0]);
        for(y=[PANEL_Y-.24,PANEL_Y+PANEL_D])translate([70,y,1.90])cube([10,.24,1.0]);
    }
}
module hpd_components(){
    // Maximum-height envelopes at the top-side KiCad locations. Internal substrate top Z=7.55.
    translate([224-1.25,166-1.15,7.55])cube([2.50,2.30,1.20]);
    for(p=[[220.20,166],[221.90,163.90],[227,165.35],[227,168]])
        translate([p[0]-.60,p[1]-.35,7.55])cube([1.20,.70,.65]);
}
module inner_trim(){panel_frame();}
MODULE_H=[[102,106],[246,106],[132,117.8],[149,140],[219,140]];
module main_pcb(){
    difference(){
        rect(40,102,6.35,268,112,1.2,.05);
        for(s=[0,1])side_transform(s)translate([39,161.5,6.15])cube([50.5,54,1.8]);
        for(p=MODULE_H)hole_at(p,6.20,1.65,3.15);
        for(x=[102,246]){hole_at([x-10,184.25],6.20,1.65,1.6);hole_at([x+10,184.25],6.20,1.65,1.1);}
        for(p=[[95,206],[174,208],[253,206],[48,110],[200,108],[300,110]])hole_at(p,6.22,1.57,2.2);
    }
}
module io_pcbs(){
    for(s=[0,1])side_transform(s)difference(){rect(2,116,3.35,34,96,1,.05);
        for(y=[122,206])hole_at([19,y],3.25,1.4,2.2);}
}
module fan_pair(){
    for(s=[0,1])side_transform(s)translate([64,188,3.15])cylinder(r=23.7,h=5.69,$fn=72);
}
BATTERY_UNLOCK = false;
module battery_pack(){difference(){
    rect(29,9,3.16,290,86,6.5,2.5);
    for(side=[0,1])side_transform(side)for(y=[28,71])
        rect(27.9,y-.28,3.0,4.3,7.56,1.42,.6);
}}
// Modules face the removable D-panel. The PCB, packages and retention heads
// are separate solids so orientation and screwdriver access can be inspected.
module field_parts(){
    for(i=[1,2])bay(i)m2_card(i==SSD_SERVICE_BAY?SSD_ANGLE:0,i==SSD_SERVICE_BAY?SSD_WITHDRAW:0);
    difference(){rect(145,125.2,5.13,78,29.6,1.0,.9);for(x=[149,219])hole_at([x,140],5,1.35,2.4);}
    difference(){rect(121,115,5.32,22,30,.78,.65);hole_at([132,117.8],5.18,1.20,2.45);}
}
module service_packages(){
    for(i=[1,2])bay(i)m2_packages(i==SSD_SERVICE_BAY?SSD_ANGLE:0,i==SSD_SERVICE_BAY?SSD_WITHDRAW:0);
    rect(123,122,4.39,18,19,.94,.6);
    rect(152,127,3.65,64,26,1.48,.96);
}
// Swaged M2 insert envelope with flange on the keyboard side of the PCB.
module module_inserts(){
    for(x=[102,246])difference(){hole_at([x,106],4.81,1.34,3.55);hole_at([x,106],4.80,1.37,2.12);}
    for(p=MODULE_H)difference(){
        union(){hole_at(p,6.14,1.42,2.95);hole_at(p,7.55,.37,4.0);}
        hole_at(p,6.10,1.9,1.65);
    }
}
module storage_sockets(){for(i=[1,2])bay(i)m2_socket();}
module module_screws(){
    for(i=[1,2])if(i!=SSD_SERVICE_BAY || (SSD_ANGLE==0 && SSD_WITHDRAW==0))screw([i==1?102:246,106],3.46,4.15,2.0,.55,3.12);
    screw([132,117.8],4.77,3.7,2.0,.55,1.8);
    for(x=[149,219])screw([x,140],4.57,3.7,2,.56,1.98);
}
module sinks(){for(s=[0,1])side_transform(s){
    for(i=[0:14])rect(72.55+i*1.60,220,3.30,.48,15.85,4.65,.20);
}}
module io_metals(){
    for(s=[0,1])side_transform(s){
        for(y=(s==0?[196,178]:[196]))difference(){translate([2.95,0,0])side_port(y,7.1,8.67,3.02,1.46,6.3);
            translate([2.74,0,0])side_port(y,7.1,8.05,2.48,1.15,7.1);}
        yy=s==0?130:174;
        difference(){translate([2.95,0,0])side_port(yy,7.05,13.73,5.25,.49,8.6);translate([2.74,0,0])side_port(yy,7.05,13.05,4.62,.32,9.2);}
    }
    difference(){translate([3.1,0,0])hdmi_open(154,7.05,7.4);
        translate([2.85,154,7.05])scale([1,.934,.86])translate([0,-154,-7.05])hdmi_open(154,7.05,8.1);}
    // Full-size SD socket shell. The card enters from the side above the right PCB.
    side_transform(1)difference(){
        rect(1.93,132.78,4.35,31.40,26.44,3.75,.42);
        rect(1.70,133.77,5.27,30.48,24.46,2.46,.21);
    }
    side_transform(1)difference(){translate([2.95,0,0])side_port(124,6.95,4.23,4.23,2.10,6.1);
        translate([2.75,0,0])side_port(124,6.95,3.54,3.54,1.76,6.7);}
}
module fan_ducts(){
    for(s=[0,1])side_transform(s) difference(){
        translate([0,0,3.30])linear_extrude(4.6)
            polygon([[65,202],[82,196],[88,210],[88,214.6],[96.5,219.3],[96.5,237.0],[71.5,237.0],[71.5,220],[65,211]]);
        translate([0,0,3.12])linear_extrude(5.0)
            polygon([[66,201],[81.5,196],[87.2,210.2],[87.2,214.95],[95.7,219.8],[95.7,238],[72.3,238],[72.3,219.7],[65.8,210.8]]);
        translate([64,188,3])cylinder(r=23.84,h=6.2);
        translate([22,213.4,3])cube([43.4,20,6]);
        translate([65,236.13,3])cube([36,4,6]);
    }
}
module speakers(){for(x=[4.2,W-20.2])rect(x,23,3.12,16,53,6.35,2);}
module battery_stops(unlock=BATTERY_UNLOCK){
    for(side=[0,1])side_transform(side)translate([unlock?-2.6:0,0,0])difference(){
        union(){rect(23.05,26,3.52,5.7,54,1.14,.85);
            for(y=[28,71])rect(27.7,y,3.54,3.45,7,.65,.65);}
        for(y=[39,67])hull(){hole_at([24.25,y],3.35,1.55,2.12);hole_at([26.85,y],3.35,1.55,2.12);}
    }
}
module battery_guides(){
    for(side=[0,1])side_transform(side)for(y=[39,67]){
        hole_at([24.25,y],3.04,.43,3.15);
        hole_at([24.25,y],3.46,1.32,1.80);
        hole_at([24.25,y],4.76,6.08,3.6);
    }
}
module bottom_service(offset=0,release=0){translate([0,0,-offset]){cover();feet();retainers();cover_screws(release);service_mark();}}
// 0402 maximum package allowance; centres come from the native P15 PCB.
module display_passives(){
    for(g=[0:4], k=[0:1])let(mid=209.5+g*1.5+(g-2)*.95, x=mid+(k==0?-.53:.53))
        translate([x-.35,156.40-.60,5.65])cube([.70,1.20,.65]);
}
module layout(){color([.15,.16,.16])hpd_components();connector_study();rf_interface();color([.40,.31,.22])display_passives();color([.17,.19,.20])storage_sockets();color([.22,.23,.24])touch_carrier();
    color([.13,.15,.17])service_packages();color([.52,.54,.55]){module_inserts();module_screws();}color([.18,.21,.22]){speakers();fan_ducts();battery_stops();battery_guides();}
    color([.19,.30,.30])battery_pack();color([.18,.33,.25]){main_pcb();io_pcbs();}
    color([.16,.18,.19])fan_pair();color([.33,.43,.35])field_parts();
    color([.60,.40,.25])sinks();color([.48,.51,.52])io_metals();
}

module system_view(service=false) {
    if(!service)color(DARK)service_caps();
    if(!service){color(C_FRAME){shell_base();cover();} color(DARK){cover_screws();retainers();feet();} color([.43,.45,.46])service_mark();color([.76,.8,.69])light_pipe();if(SHOW_LID)color(DARK)lid_pose(){inner_trim();panel_fasteners();panel_pads_front();panel_pads_back();edge_pads();camera_window();} color(C_FRAME){cover_bosses();board_supports();}color(DARK)pcb_screws();layout(); if(SHOW_LID)color(C_FRAME)lid_pose()shell_lid();}
    for(side=[0,1])side_transform(side){
        color(STEEL)base_leaf();color(DARK){spindle();shaft_retainer();}color(DARK)base_screws();
        if(service)color(C_FRAME)frame_lands();
        if(SHOW_LID)lid_pose(){color(STEEL)lid_rail();color(DARK)lid_screws();color([0.64,0.46,0.2])nutstrip();}
    }
    for(i=[0:1]){
        l=lanes[i];
        color(C_FRAME)removable_saddle(l);
        if(!service){color(STEEL)upper_guard_screws(l);}
        if(SHOW_HARNESSES){color(cable_color(i))lane_tube(i);color(DARK)fixed_collar(l);
            if(SHOW_LID)lid_pose(){color(cable_color(i))lane_tube(i,true);color(DARK){tail_collar(l);moving_boot(i);}color(STEEL)lid_keepers(l);}}
    }
    if(!service){
        color(DARK)privacy_track();color([0.85,0.32,0.12])signal_inlay();color(DARK)privacy_cap();
        if(SHOW_CONTEXT){color(DARK)keycaps();color(DARK)key_tray();color(C_FRAME)touch_surface();
            if(SHOW_LID)lid_pose(){color([.105,.11,.105])panel_body();color(DARK)glass();}}
    }
}
// Normalized inspection travel; 1 separates the components for viewing.
PANEL_SPREAD=0;
module panel_service_view(spread=0){
    color(C_FRAME)shell_lid();
    color(DARK){panel_pads_back();edge_pads();camera_window();}
    for(side=[0,1])side_transform(side){
        color(STEEL)lid_rail();color(DARK)lid_screws();color([.47,.38,.25])nutstrip();
    }
    for(i=[0,1]){
        color(cable_color(i))lane_tube(i,true);
        color(DARK){tail_collar(lanes[i]);moving_boot(i);}
        color(STEEL)lid_keepers(lanes[i]);
    }
    translate([0,0,-32*spread]){
        color([.14,.16,.17])panel_body();color([.06,.09,.10])glass();
    }
    translate([0,0,-64*spread]){
        color(DARK)inner_trim();color([.40,.26,.18])panel_pads_front();
    }
    color(STEEL)translate([0,0,-74*spread])panel_fasteners();
}
DISPLAY_WITHDRAW=0;
// The STEP exporter includes the definitions and selects one component at a time.
if(PART=="step_component") {}
else if(PART=="panel_limit")panel_limit();
else if(PART=="panel_bezel")panel_frame();
else if(PART=="panel_fasteners")panel_fasteners();
else if(PART=="panel_body")panel_body();
else if(PART=="rail")lid_rail();
else if(PART=="panel_fit")panel_service_view(PANEL_SPREAD);
else if(PART=="interface_fit"){color([.13,.26,.22,.55])main_pcb();color([.16,.32,.25,.65])field_parts();
    connector_study(DISPLAY_WITHDRAW);rf_interface();for(i=[0,1]){
        color(cable_color(i))lane_tube(i);color(C_FRAME)removable_saddle(lanes[i]);color(DARK)fixed_collar(lanes[i]);}}
else if(PART=="saddle_edp") removable_saddle(lanes[0]);
else if(PART=="saddle_rf") removable_saddle(lanes[1]);
else if(PART=="fixed_collar_edp") fixed_collar(lanes[0]);
else if(PART=="fixed_collar_rf") fixed_collar(lanes[1]);
else if(PART=="lid_collar_edp") tail_collar(lanes[0]);
else if(PART=="lid_collar_rf") tail_collar(lanes[1]);
else if(PART=="keeper") keeper_screw([0,0]);
else if(PART=="shaft") spindle();
else if(PART=="shaft_retainer") shaft_retainer();
else if(PART=="hinge_rail") lid_rail();
else if(PART=="bottom_cover") translate([0,0,-0.45]) cover();
else if(PART=="fascia") translate([0,0,-0.45]) service_caps();
else if(PART=="midframe") translate([0,0,-0.45]) {shell_base();cover_bosses();board_supports();}
else if(PART=="lid") translate([0,0,-0.45]) shell_lid();
else if(PART=="slider") translate([0,0,-0.45]) privacy_cap();
else translate([0,0,-0.45]) if(VIEW=="bottom") bottom_service();else if(VIEW=="exploded"){color(C_FRAME){shell_base();cover_bosses();board_supports();}color(DARK)pcb_screws();layout();color(DARK)bottom_service(24,2.9);} else if(VIEW=="internal"){layout();system_view(true);} else if(VIEW=="section")intersection(){system_view();translate([38,184,-1])cube([14,86,85]);}
else system_view(VIEW=="service");
