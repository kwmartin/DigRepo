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
N 1040 770 1130 770 {lab=N0}
C {custom_devs/lab1_wire.sym} 1085 770 0 0 {name=g1 lab=N0 pinnumber=1}
N 1190 770 1210 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1210 770 0 1 {name=g2 lab=OUT pinnumber=1}
N 750 730 770 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 770 730 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
N 750 760 770 760 {lab=IN}
C {custom_devs/lab1_pin.sym} 770 760 0 1 {name=g4 lab=IN pinnumber=1}
N 730 790 750 790 {lab=OUT}
C {custom_devs/lab1_pin.sym} 730 790 0 0 {name=g5 lab=OUT pinnumber=1}
N 970 790 980 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 790 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1120 790 1130 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1120 820 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 960 770 980 770 {lab=IN}
C {custom_devs/lab1_pin.sym} 960 770 0 0 {name=g8 lab=IN pinnumber=1}
C {custom_devs/title.sym} 820 650 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/INV16_1X1.sym} 980 740 0 0 {name=INV0 spiceprefix=X}
C {custom_devs/ipin.sym} 750 760 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 750 730 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 750 790 0 0 {name=g11 lab=OUT pinnumber=1}
C {diglib28/sym/INV20_1X1.sym} 1130 740 0 0 {name=INV1[0:3] spiceprefix=X}
N 1120 790 1120 820 {lab=VDD,VSS}
