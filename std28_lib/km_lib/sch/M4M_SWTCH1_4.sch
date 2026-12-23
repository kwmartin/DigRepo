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
N 800 640 820 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 820 640 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 780 700 800 700 {lab=OUT[5:0]}
C {custom_devs/lab1_pin.sym} 780 700 0 0 {name=g2 lab=OUT[5:0] pinnumber=1}
N 1040 700 1050 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 700 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 800 670 820 670 {lab=IN[5:0]}
C {custom_devs/lab1_pin.sym} 820 670 0 1 {name=g4 lab=IN[5:0] pinnumber=1}
N 1040 810 1050 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 810 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 1110 790 1130 790 {lab=OUT[2:0]}
C {custom_devs/lab1_pin.sym} 1130 790 0 1 {name=g6 lab=OUT[2:0] pinnumber=1}
N 1030 790 1050 790 {lab=IN[5:3]}
C {custom_devs/lab1_pin.sym} 1030 790 0 0 {name=g7 lab=IN[5:3] pinnumber=1}
N 1110 680 1130 680 {lab=OUT[5:3]}
C {custom_devs/lab1_pin.sym} 1130 680 0 1 {name=g8 lab=OUT[5:3] pinnumber=1}
C {custom_devs/title.sym} 850 560 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 800 640 0 0 {name=g9 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 800 700 0 0 {name=g10 lab=OUT[5:0] pinnumber=1}
C {custom_devs/ipin.sym} 800 670 0 0 {name=g11 lab=IN[5:0] pinnumber=0}
C {diglib28/sym/TI_HI.sym} 1050 650 0 0 {name=TIHI[5:3] spiceprefix=X}
C {diglib28/sym/INV4_1X1.sym} 1050 760 0 0 {name=INV[2:0] spiceprefix=X}
