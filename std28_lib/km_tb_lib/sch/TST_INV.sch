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
N 980 690 1000 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 980 690 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 980 670 1000 670 {lab=IN}
C {custom_devs/lab1_pin.sym} 980 670 0 0 {name=g2 lab=IN pinnumber=1}
N 1060 670 1080 670 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1080 670 0 1 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 870 550 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/INV2_1X1.sym} 1000 640 0 0 {name=INV1 spiceprefix=X}
C {custom_devs/ipin.sym} 800 630 0 0 {name=p1 lab=IN pinnumber=0}
C {custom_devs/opin.sym} 800 690 0 0 {name=p2 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 800 660 0 0 {name=p3 lab=VDD,VSS pinnumber=0}
