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
N 1950 140 1980 140 {lab=OUT}
N 770 800 780 800 {lab=VDD,VSS}
N 1110 820 1120 820 {lab=VDD,VSS}
N 760 780 780 780 {lab=S[1:0]}
N 350 140 380 140 {lab=D[3:0]}
N 1300 780 1340 780 {lab=OUT}
N 1100 800 1120 800 {lab=D[3:0]}
N 350 110 380 110 {lab=S[1:0]}
N 350 80 380 80 {lab=VDD,VSS}
N 1020 780 1120 780 {lab=S2_[3:0]}
N 900 780 1020 780 {lab=S2_[3:0]}
C {custom_devs/lab1_pin.sym} 1950 140 0 0 {\{name=g1 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 800 0 0 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 820 0 0 {\{name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 780 0 0 {\{name=g4 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 140 0 1 {\{name=g5 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 780 0 1 {\{name=g6 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 800 0 0 {\{name=g7 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1040 780 0 1 {\{name=g8 lab=S2_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 110 0 1 {\{name=g9 lab=S[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 80 0 1 {\{name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 1980 140 0 0 {\{name=g11 lab=OUT pinnumber=1}
C {km_lib/sym/KM_DEC_2X4.sym} 780 750 0 0 {name=DCDR}
C {km_lib/sym/KM_MX_4X1.sym} 1120 750 0 0 {name=MUX}
C {custom_devs/ipin.sym} 350 140 0 0 {\{name=g12 lab=D[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 350 110 0 0 {\{name=g13 lab=S[1:0] pinnumber=0}
C {custom_devs/ipin.sym} 350 80 0 0 {\{name=g14 lab=VDD,VSS pinnumber=0}
