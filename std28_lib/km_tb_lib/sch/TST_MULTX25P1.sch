v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
F {}
E {}
N 910 620 930 620 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 620 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 910 600 930 600 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 910 600 0 0 {name=g2 lab=IN[15:0] pinnumber=1}
N 1090 600 1110 600 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1110 600 0 1 {name=g3 lab=OUT[15:0] pinnumber=1}
C {custom_devs/title.sym} 720 500 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/M1M_MULTX25P1.sym} 930 570 0 0 {name=MLT1 spiceprefix=X}
C {custom_devs/ipin.sym} 660 580 0 0 {name=p1 lab=IN[15:0] pinnumber=0}
C {custom_devs/opin.sym} 660 640 0 0 {name=p2 lab=OUT[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 660 610 0 0 {name=p3 lab=VDD,VSS pinnumber=0}
