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
N 1330 750 1340 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1330 750 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 1320 710 1340 710 {lab=Q[3:0]}
C {custom_devs/lab1_pin.sym} 1320 710 0 0 {name=g2 lab=Q[3:0] pinnumber=1}
N 1320 690 1340 690 {lab=MLT[3:0]}
C {custom_devs/lab1_pin.sym} 1320 690 0 0 {name=g3 lab=MLT[3:0] pinnumber=1}
N 1480 690 1500 690 {lab=OUT[7:0]}
C {custom_devs/lab1_pin.sym} 1500 690 0 1 {name=g4 lab=OUT[7:0] pinnumber=1}
C {custom_devs/title.sym} 1140 570 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/KM_COEFMLT_4X4.sym} 1340 640 0 0 {name=MLT1 spiceprefix=X}
C {custom_devs/ipin.sym} 1080 650 0 0 {name=p1 lab=MLT[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 1080 680 0 0 {name=p2 lab=Q[3:0] pinnumber=0}
C {custom_devs/opin.sym} 1080 740 0 0 {name=p3 lab=OUT[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 1080 710 0 0 {name=p4 lab=VDD,VSS pinnumber=0}
