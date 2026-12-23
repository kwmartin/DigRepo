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
N 770 690 790 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 790 690 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 750 720 770 720 {lab=OUT}
C {custom_devs/lab1_pin.sym} 750 720 0 0 {name=g2 lab=OUT pinnumber=1}
N 1290 750 1310 750 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1310 750 0 1 {name=g3 lab=OUT pinnumber=1}
N 1130 710 1150 710 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1130 710 0 0 {name=g4 lab=VDD pinnumber=1}
N 950 840 950 770 {lab=GP}
N 1110 860 1130 860 {lab=GP}
N 1130 860 1130 770 {lab=GP}
N 1130 730 1150 730 {lab=GP}
N 1130 770 1130 730 {lab=GP}
N 1130 770 1150 770 {lab=GP}
N 950 840 970 840 {lab=GP}
N 950 880 970 880 {lab=GP}
N 950 880 950 840 {lab=GP}
N 950 770 1130 770 {lab=GP}
C {custom_devs/lab_wire2.sym} 950 795 0 0 {name=g5 lab=GP pinnumber=1}
N 950 900 970 900 {lab=VSS}
C {custom_devs/lab_pin2.sym} 950 900 0 0 {name=g6 lab=VSS pinnumber=1}
C {devices/title.sym} 840 610 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 770 690 0 0 {name=g7 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 770 720 0 0 {name=g8 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_2P.sym} 1150 700 0 0 {name=TARY_1 spiceprefix=X}
C {km_lib/sym/KM_TRN_2N.sym} 970 810 0 0 {name=TARY_2 spiceprefix=X}
