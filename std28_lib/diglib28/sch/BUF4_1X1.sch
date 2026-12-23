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
N 740 810 760 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 760 810 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 740 840 760 840 {lab=IN}
C {custom_devs/lab1_pin.sym} 760 840 0 1 {name=g2 lab=IN pinnumber=1}
N 720 870 740 870 {lab=OUT}
C {custom_devs/lab1_pin.sym} 720 870 0 0 {name=g3 lab=OUT pinnumber=1}
N 1150 850 1170 850 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1170 850 0 1 {name=g4 lab=OUT pinnumber=1}
N 1080 870 1090 870 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1080 900 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
N 950 850 970 850 {lab=IN}
C {custom_devs/lab1_pin.sym} 950 850 0 0 {name=g6 lab=IN pinnumber=1}
N 960 870 970 870 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 960 870 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 1030 850 1090 850 {lab=N0}
C {custom_devs/lab1_wire.sym} 1060 850 0 0 {name=g8 lab=N0 pinnumber=1}
C {custom_devs/title.sym} 810 730 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 740 840 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 740 810 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 740 870 0 0 {name=g11 lab=OUT pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 970 820 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV4_1X1.sym} 1090 820 0 0 {name=INV1 spiceprefix=X}
N 1080 870 1080 900 {lab=VDD,VSS}
