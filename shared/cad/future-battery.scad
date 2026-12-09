// Future sealed-pack RFQ geometry, assembly coordinates in mm.
// Maximum new-pack heights already include manufacturing tolerance.
// No effect on stock assemblies, electrical pinouts or purchase quantities.
MODEL="A14"; // [A14,P15,Box]
VIEW="review"; // [review,pack,screen,protection,lead,lift]
$fn=36;
function seat(model)=model=="A14"?.775:model=="P15"?1.40:1.45;
// [x,y,width,depth,height] of finished pack, including seals and protection.
function zones(m)=m=="A14"?[
    [31,4.8,246,118.2,3.45],
    [31,4.8,246,80.2,4.65],
    [31,4.8,53,80.2,5.20],[224,4.8,53,80.2,5.20]
]:m=="P15"?[[28,7,292,97,6.60]]:
  m=="Box"?[[11.4,2.8,95,53.5,4.28]]:assert(false,"No traction/UPS pack in this model") [];
module future_pack(m,screen=false){
    tol=screen?.10:0;
    for(r=zones(m))
        translate([r[0]-tol,r[1]-tol,seat(m)])
            cube([r[2]+2*tol,r[3]+2*tol,screen?r[4]*1.10+.20:r[4]]);
}
// This space is inside the finished-pack volume. Hardware height includes insulation.
module protection(m){
    r=m=="A14"?[144,101,20,22,3.20]:
      m=="P15"?[203,94,26,10,5.80]:[100.4,17,6,24,4.00];
    translate([r[0],r[1],seat(m)])cube([r[2],r[3],r[4]]);
}
// Volume needed beyond the lead root, to the existing board-side reservation.
// This is a routing budget; supplier still specifies strain relief and connector.
module lead(m){
    if(m=="A14") translate([147,123,2.60]) cube([14,14,2]);
    if(m=="P15") translate([204,104,4.55]) cube([24,5.05,2.70]);
    if(m=="Box") translate([106.4,22.5,2.80]) cube([3.0,8.0,2.20]);
}
// Lifting-tab space after removing bottom cover (Box: after board removal).
module lift_slot(m){
    r=m=="A14"?[77,123.2,23,8]:m=="P15"?[112,104.2,22,3.0]:
                                      [90.5,56.5,14,4.0];
    translate([r[0],r[1],seat(m)]) cube([r[2],r[3],1.0]);
}
if(VIEW=="pack") future_pack(MODEL);
if(VIEW=="screen") future_pack(MODEL,true);
if(VIEW=="protection") protection(MODEL);
if(VIEW=="lead") lead(MODEL);
if(VIEW=="lift") lift_slot(MODEL);
if(VIEW=="review"){
    color("#739e89") difference(){future_pack(MODEL);protection(MODEL);}
    color("#d8a453") protection(MODEL);
    color("#657da0") lead(MODEL);
    color("#b98a9c") lift_slot(MODEL);
}
