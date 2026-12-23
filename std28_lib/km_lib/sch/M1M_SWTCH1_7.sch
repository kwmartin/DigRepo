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
N 540 750 560 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 560 750 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 520 810 540 810 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 520 810 0 0 {name=g2 lab=OUT[15:0] pinnumber=1}
N 540 780 560 780 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 560 780 0 1 {name=g3 lab=IN[15:0] pinnumber=1}
N 960 850 970 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 960 850 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 950 790 970 790 {lab=VSS,VSS,VSS,VSS,IN[15:4]}
C {custom_devs/lab_pin2.sym} 950 790 0 0 {name=g5 lab=VSS,VSS,VSS,VSS,IN[15:4] pinnumber=1}
N 950 810 970 810 {lab=VSS,VSS,IN[15:2]}
C {custom_devs/lab_pin2.sym} 950 810 0 0 {name=g6 lab=VSS,VSS,IN[15:2] pinnumber=1}
N 950 770 970 770 {lab=VSS}
C {custom_devs/lab_pin2.sym} 950 770 0 0 {name=g7 lab=VSS pinnumber=1}
N 1110 790 1130 790 {lab=P}
C {custom_devs/lab1_pin.sym} 1130 790 0 1 {name=g8 lab=P pinnumber=1}
N 1110 770 1130 770 {lab=G}
C {custom_devs/lab1_pin.sym} 1130 770 0 1 {name=g9 lab=G pinnumber=1}
N 1110 810 1130 810 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1130 810 0 1 {name=g10 lab=OUT[15:0] pinnumber=1}
N 1110 830 1130 830 {lab=CO}
C {custom_devs/lab1_pin.sym} 1130 830 0 1 {name=g11 lab=CO pinnumber=1}
C {custom_devs/title.sym} 580 670 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 540 750 0 0 {name=g12 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 540 810 0 0 {name=g13 lab=OUT[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 540 780 0 0 {name=g14 lab=IN[15:0] pinnumber=0}
C {km_lib/sym/CLA16.sym} 970 740 0 0 {name=ADDR1 spiceprefix=X}
