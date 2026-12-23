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
N 690 740 710 740 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 710 740 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 690 770 710 770 {lab=IN}
C {custom_devs/lab1_pin.sym} 710 770 0 1 {name=g2 lab=IN pinnumber=1}
N 670 800 690 800 {lab=OUT}
C {custom_devs/lab1_pin.sym} 670 800 0 0 {name=g3 lab=OUT pinnumber=1}
N 1100 780 1120 780 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1120 780 0 1 {name=g4 lab=OUT pinnumber=1}
N 1030 800 1040 800 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1030 830 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
N 900 780 920 780 {lab=IN}
C {custom_devs/lab1_pin.sym} 900 780 0 0 {name=g6 lab=IN pinnumber=1}
N 910 800 920 800 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 800 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 980 780 1040 780 {lab=N0}
C {custom_devs/lab1_wire.sym} 1010 780 0 0 {name=g8 lab=N0 pinnumber=1}
C {custom_devs/title.sym} 760 660 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 690 770 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 690 740 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 690 800 0 0 {name=g11 lab=OUT pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 920 750 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV8_1X1.sym} 1040 750 0 0 {name=INV1 spiceprefix=X}
N 1030 800 1030 830 {lab=VDD,VSS}
