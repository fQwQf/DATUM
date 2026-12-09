// ICORE-3572Q38 space reservation in the seven-position Box assembly, mm.
use <field-terminal.scad>
use <dual-lan-fit.scad>
PART="layout"; // [layout,module,ssd,wifi]
EXTRA_STACK=1.0; // Trial allowance beyond nominal uninstalled 5.50, confirm on mated parts.
module q38() {translate([61.5,40.7,8.30]) cube([38,38,5.50+EXTRA_STACK]);}
module low_ssd(){translate([9,18.1,10.10]) cube([80,22,2.30]);}
module front_wifi(){translate([91,7,12.4]) cube([22,30,2.40]);}
if(PART=="module" || PART=="layout") color("#ab894e") q38();
if(PART=="ssd" || PART=="layout") color("#516f79") low_ssd();
if(PART=="wifi" || PART=="layout") color("#956a89") front_wifi();
if(PART=="layout"){
    color("#587663") port_main();
    color("#778579") io_card();
    color("#b4a38c") package_body(true);
    color("#727d80") terminal_carrier();
}
