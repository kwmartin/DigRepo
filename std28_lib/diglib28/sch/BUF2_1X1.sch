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
N 750 750 770 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 770 750 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 750 780 770 780 {lab=IN}
C {custom_devs/lab1_pin.sym} 770 780 0 1 {name=g2 lab=IN pinnumber=1}
N 730 810 750 810 {lab=OUT}
C {custom_devs/lab1_pin.sym} 730 810 0 0 {name=g3 lab=OUT pinnumber=1}
N 1090 810 1100 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1090 840 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 960 790 980 790 {lab=IN}
C {custom_devs/lab1_pin.sym} 960 790 0 0 {name=g5 lab=IN pinnumber=1}
N 970 810 980 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 810 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1040 790 1100 790 {lab=N0}
C {custom_devs/lab1_wire.sym} 1070 790 0 0 {name=g7 lab=N0 pinnumber=1}
N 1160 790 1180 790 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1180 790 0 1 {name=g8 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 820 670 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 750 780 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 750 750 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 750 810 0 0 {name=g11 lab=OUT pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 980 760 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1100 760 0 0 {name=INV1 spiceprefix=X}
N 1090 810 1090 840 {lab=VDD,VSS}
