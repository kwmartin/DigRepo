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
N 850 770 870 770 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 870 770 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 850 800 870 800 {lab=IN}
C {custom_devs/lab1_pin.sym} 870 800 0 1 {name=g2 lab=IN pinnumber=1}
N 830 830 850 830 {lab=OUT}
C {custom_devs/lab1_pin.sym} 830 830 0 0 {name=g3 lab=OUT pinnumber=1}
N 1070 830 1080 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1070 830 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 1210 830 1220 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1210 860 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
N 1060 810 1080 810 {lab=IN}
C {custom_devs/lab1_pin.sym} 1060 810 0 0 {name=g6 lab=IN pinnumber=1}
N 1280 810 1300 810 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1300 810 0 1 {name=g7 lab=OUT pinnumber=1}
N 1140 810 1220 810 {lab=N0}
C {custom_devs/lab1_wire.sym} 1180 810 0 0 {name=g8 lab=N0 pinnumber=1}
C {custom_devs/title.sym} 920 690 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 850 800 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 850 770 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 850 830 0 0 {name=g11 lab=OUT pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 1080 780 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV16_1X1.sym} 1220 780 0 0 {name=INV1 spiceprefix=X}
N 1210 830 1210 860 {lab=VDD,VSS}
