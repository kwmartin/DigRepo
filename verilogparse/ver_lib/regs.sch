v {xschem version=3.0.0 file_version=1.2 }
G {}
K {type=subcircuit
xxxverilog_format="@symname #( @nbits, @circuit ) @name ( @pinlist );"
template="name=x1 nbits=8 nregs=1 circuit=sync"
generic_type="circuit=string"
}
V {}
S {}
E {}
L 4 60 -200 80 -200 {}
L 4 60 -160 80 -160 {}
L 4 160 -200 180 -200 {}
L 4 60 -180 80 -180 {}
L 4 80 -220 80 -120 {}
L 4 80 -120 160 -120 {}
L 4 160 -220 160 -120 {}
L 4 80 -220 160 -220 {}
L 4 60 -140 80 -140 {}
B 5 57.5 -202.5 62.5 -197.5 {name=IN[nbits-1:0]
dir=in
pinnumber=1}
B 5 57.5 -162.5 62.5 -157.5 {name=INIT
dir=in
pinnumber=3}
B 5 177.5 -202.5 182.5 -197.5 {name=QP[nbits-1:0]
dir=out
verilog_type=reg
pinnumber=5}
B 5 57.5 -182.5 62.5 -177.5 {name=SET[nbits-1:0]
dir=in
pinnumber=2}
B 5 57.5 -142.5 62.5 -137.5 {name=CLK
dir=in
pinnumber=4}
T {@nbits} 80 -240 0 0 0.2 0.2 {}
T {@symname} 80 -220 0 0 0.2 0.2 {}
T {@name} 150 -240 0 0 0.2 0.2 {}
T {type=@circuit} 80 -260 0 0 0.2 0.2 {}
