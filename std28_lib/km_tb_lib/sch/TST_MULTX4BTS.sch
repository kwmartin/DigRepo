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
N 930 740 950 740 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 740 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 930 700 950 700 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 930 700 0 0 {name=g2 lab=IN[15:0] pinnumber=1}
N 930 720 950 720 {lab=K[3:0]}
C {custom_devs/lab1_pin.sym} 930 720 0 0 {name=g3 lab=K[3:0] pinnumber=1}
N 1090 720 1110 720 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1110 720 0 1 {name=g4 lab=OUT[15:0] pinnumber=1}
C {custom_devs/title.sym} 740 600 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/M1M_MULTX4BTS.sym} 950 670 0 0 {name=MLT1 spiceprefix=X}
C {custom_devs/ipin.sym} 680 680 0 0 {name=p1 lab=IN[15:0] pinnumber=0}
C {custom_devs/ipin.sym} 680 710 0 0 {name=p2 lab=K[3:0] pinnumber=0}
C {custom_devs/opin.sym} 680 770 0 0 {name=p3 lab=OUT[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 680 740 0 0 {name=p4 lab=VDD,VSS pinnumber=0}
