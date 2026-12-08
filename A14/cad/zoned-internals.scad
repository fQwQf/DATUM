use <../../shared/cad/board-mounts.scad>
// Finished sealed pouch body sizes, not active-stack sizes. All coordinates in mm.
use <internal-fit.scad>
use <../../shared/cad/DATUM_v44_common.scad>

function a14_cells(flat) = [
    [25,5,61,76,flat ? 5.0 : 3.8], [222,5,61,76,flat ? 5.0 : 3.8],
    [89,5,63,76,flat ? 4.5 : 3.2], [156,5,63,76,flat ? 4.5 : 3.2],
    [6,84,136,52,3.2], [166,84,136,52,3.2]
];
function a14_ceiling(flat,i) = i<2 ? (flat ? 7.45 : 6.10) : i<4 ? (flat ? 6.85 : 5.45) : 5.45;
function a14_gauge(t) = (t+0.10)*1.10 + 0.12 + 0.20;

module a14_palm_reliefs(flat) {
    for (x=[24,221]) translate([x,4,5.70]) cube([63,78,a14_ceiling(flat,0)-5.70]);
    if (flat) translate([87,3,5.70]) cube([134,85,1.45]);
}

module a14_zoned(flat=false,part="all") {
    cells=a14_cells(flat);
    if (part=="all" || part=="cells" || part=="gauge")
        for (i=[0:5]) let(c=cells[i])
            color(i<2 ? [0.24,0.45,0.37] : i<4 ? [0.35,0.57,0.47] : [0.45,0.64,0.57])
                translate([c[0],c[1],0.95]) cube([c[2],c[3],part=="gauge" ? a14_gauge(c[4]) : c[4]]);
    if (part=="all" || part=="bms")
        color([0.19,0.32,0.25]) translate([144,87,1.0]) cube([20,44,2.9]);
    // Tabs fold into gutter between the cell rows and into the centre spine.
    if (part=="harness") {
        translate([25,81.2,1.2]) cube([258,2.6,2.6]);
        translate([150,83.8,1.2]) cube([8,3.2,2.6]);
        translate([148,131,3.1]) cube([12,16,1.8]);
        translate([142.15,93,1.2]) cube([1.85,35,2.6]);
        translate([164,93,1.2]) cube([1.85,35,2.6]);
        translate([201,202,3.55]) cube([8,7,1.3]);
    }
    if (part=="keyboard_margin") translate([8,88.5,5.45]) cube([292,49,0.30]);
    if (part=="finger") translate([152.25,4,0.95]) cube([3.5,27,2.4]);
    if (part=="all" || part=="carrier") {
        // Low profile rails support the removable pack perimeter, outside the pouches.
        for (x=[23.7,283.25]) translate([x,15,0.75]) cube([0.65,60,1.8]);
        for (x=[5,302.25]) translate([x,95,0.75]) cube([0.75,35,1.8]);
        for (x=[37,250]) translate([x,3.5,0.75]) cube([18,1,1.8]);
        for (x=[20,272]) translate([x,136.5,0.75]) cube([16,0.8,1.8]);
    }
    if (part=="all" || part=="speakers")
        for(x=[4,284]) translate([x,5,1.1]) color([0.28,0.30,0.34]) rounded_rect(19,76,4.4,2);
    if (part=="all" || part=="backer") translate([0,0,flat ? 1.4 : 0]) a14_internal_fit("backer");
    if (part=="all" || part=="board")
        color([0.08,0.27,0.18]) difference() {
            translate([30,138,1.95]) cube([248,64,0.8]);
            board_drills("A14");
        }
    if (part=="all" || part=="ssd")
        color([0.18,0.24,0.18]) translate([188,141,3.35]) cube([80,22,2.3]);
    if (part=="all" || part=="spreader")
        difference() { a14_internal_fit("spreader"); translate([187,140,4.3]) cube([83,25,1.6]); }
    for(name=["soc","tim","contacts","wifi"])
        if(part=="all" || part==name) a14_internal_fit(name);
}
