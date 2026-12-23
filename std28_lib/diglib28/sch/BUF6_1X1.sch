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
N 710 760 730 760 {lab=IN}
C {custom_devs/lab1_pin.sym} 730 760 0 1 {name=g1 lab=IN pinnumber=1}
N 710 730 730 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 730 730 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 1120 770 1140 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1140 770 0 1 {name=g3 lab=OUT pinnumber=1}
N 1050 790 1060 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 820 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 920 770 940 770 {lab=IN}
C {custom_devs/lab1_pin.sym} 920 770 0 0 {name=g5 lab=IN pinnumber=1}
N 930 790 940 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 790 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1000 770 1060 770 {lab=N0}
C {custom_devs/lab1_wire.sym} 1030 770 0 0 {name=g7 lab=N0 pinnumber=1}
N 690 790 710 790 {lab=OUT}
C {custom_devs/lab1_pin.sym} 690 790 0 0 {name=g8 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 780 650 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 710 760 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 710 730 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 940 740 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV6_1X1.sym} 1060 740 0 0 {name=INV1 spiceprefix=X}
C {custom_devs/opin.sym} 710 790 0 0 {name=g11 lab=OUT pinnumber=1}
N 1050 790 1050 820 {lab=VDD,VSS}
