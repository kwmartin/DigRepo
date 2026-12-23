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
N 800 260 820 260 {lab=FRQ[33:0]}
N 810 320 820 320 {lab=VDD,VSS}
N 800 300 820 300 {lab=CLK}
N 800 280 820 280 {lab=INIT}
N 960 280 980 280 {lab=COS[15:0]}
N 960 260 980 260 {lab=SINE[15:0]}
N 960 300 980 300 {lab=QD_OUT[15:0]}
C {custom_devs/lab1_pin.sym} 800 260 0 0 {name=g1 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 320 0 0 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 300 0 0 {name=g3 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 280 0 0 {name=g4 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 280 0 1 {name=g5 lab=COS[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 260 0 1 {name=g6 lab=SINE[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 300 0 1 {name=g7 lab=QD_OUT[15:0] pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/M1M_QD_DDFS5.sym} 820 230 0 0 {name=QD_DDFS1}
