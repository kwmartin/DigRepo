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
N 800 650 820 650 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 820 650 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 780 710 800 710 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 780 710 0 0 {name=g2 lab=OUT[9:0] pinnumber=1}
N 800 680 820 680 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 820 680 0 1 {name=g3 lab=IN[9:0] pinnumber=1}
N 1040 810 1050 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 810 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 1110 790 1130 790 {lab=OUT[6:0]}
C {custom_devs/lab1_pin.sym} 1130 790 0 1 {name=g5 lab=OUT[6:0] pinnumber=1}
N 1030 790 1050 790 {lab=IN[9:3]}
C {custom_devs/lab1_pin.sym} 1030 790 0 0 {name=g6 lab=IN[9:3] pinnumber=1}
N 1110 690 1130 690 {lab=OUT[9:7]}
C {custom_devs/lab1_pin.sym} 1130 690 0 1 {name=g7 lab=OUT[9:7] pinnumber=1}
N 1040 710 1050 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 710 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 850 570 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 800 650 0 0 {name=g9 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 800 710 0 0 {name=g10 lab=OUT[9:0] pinnumber=1}
C {custom_devs/ipin.sym} 800 680 0 0 {name=g11 lab=IN[9:0] pinnumber=0}
C {diglib28/sym/TI_LO.sym} 1050 660 0 0 {name=TILO[9:7] spiceprefix=X}
C {diglib28/sym/BUF4_1X1.sym} 1050 760 0 0 {name=BUF[6:0] spiceprefix=X}
