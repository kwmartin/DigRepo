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
N 810 640 830 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 830 640 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 790 700 810 700 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 790 700 0 0 {name=g2 lab=OUT[9:0] pinnumber=1}
N 1040 700 1050 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 700 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 810 670 830 670 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 830 670 0 1 {name=g4 lab=IN[9:0] pinnumber=1}
N 1110 680 1130 680 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 1130 680 0 1 {name=g5 lab=OUT[9:0] pinnumber=1}
C {custom_devs/title.sym} 860 560 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 810 640 0 0 {name=g6 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 810 700 0 0 {name=g7 lab=OUT[9:0] pinnumber=1}
C {custom_devs/ipin.sym} 810 670 0 0 {name=g8 lab=IN[9:0] pinnumber=0}
C {diglib28/sym/TI_LO.sym} 1050 650 0 0 {name=TILO[9:0] spiceprefix=X}
