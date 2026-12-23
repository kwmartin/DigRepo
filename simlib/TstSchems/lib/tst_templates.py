from string import Template

setTmpl = lambda tmpl, dct: Template(tmpl).substitute(dct)

HEADER = 'v {xschem version=3.1.0 file_version=1.2}\nS {}\nV {}\nE {}\n'

K_BLOCK = (
    'K {type=${ktype}\n'
    'format="${fmt}"\n'
    'template="${tmpl}"\n'
    'extra="${extra}"\n'
    'schematic=${schematic}\n'
    '}\n'
)

BODY_RECT  = 'B 4 ${x1} ${y1} ${x2} ${y2} {fill=false}\n'
PIN_BOX    = 'B 5 ${bx1} ${by1} ${bx2} ${by2} {name=${name} dir=${dir} pinnumb=${num}}\n'
PIN_STUB   = 'L 4 ${x1} ${y1} ${x2} ${y2} {}\n'
PIN_LABEL     = 'T {${name}} ${x} ${y} 0 ${flip} 0.2 0.2 {vcenter=true font=Monospace layer=4}\n'
NAME_LABEL    = 'T {${name}} ${x} ${y} 0 0 0.2 0.2 {hcenter=true font=Monospace layer=4}\n'
SUPPLY_LABEL  = 'T {${name}} ${x} ${y} 0 0 0.10 0.10 {vcenter=true font=Monospace layer=4}\n'
COMPONENT  = 'C {${sym}} ${x} ${y} ${rot} ${flip} {${attrs}}\n'
WIRE       = 'N ${x1} ${y1} ${x2} ${y2} {lab=${lab}}\n'
