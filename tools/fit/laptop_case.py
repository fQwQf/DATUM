"""Apply the documented change volumes to a frozen notebook exterior for comparison."""
from pathlib import Path
from check_internals import ROOT, render


def revised_shell(work, baseline, model):
    entry = ROOT/"shared/cad/laptop-mounts.scad"
    probe = work/"shell-change.scad"
    def shape(scad):
        probe.write_text(f'use <{entry}>\n$fn=36; {scad}')
        return render(work, probe)
    added = shape(f'union() {{ laptop_rim("{model}"); laptop_posts("{model}"); }}')
    clearance = shape(f'difference() {{ joint_mask("{model}",true); joint_mask("{model}"); }}')
    result = (baseline+added)-clearance
    if model=="A14":
        result -= shape('head_reliefs("A14");')
    return result
