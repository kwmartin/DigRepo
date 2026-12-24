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
N 160 190 190 190 {lab=CLK}
N 160 150 200 150 {lab=VDD,VSS}
N 160 210 190 210 {lab=INIT}
N 150 250 170 250 {lab=QP[7:0]}
N 150 270 170 270 {lab=QN[7:0]}
N 160 170 190 170 {lab=D[7:0]}
N 430 280 450 280 {lab=VDD,VSS}
N 430 220 450 220 {lab=D[7:0]}
N 430 240 450 240 {lab=INIT}
N 430 260 450 260 {lab=CLK}
N 650 240 670 240 {lab=QP[7:0]}
N 650 260 670 260 {lab=QN[7:0]}
N 650 220 670 220 {lab=LD}
N 150 290 170 290 {lab=LD}
C {custom_devs/title.sym} 190 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 190 190 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 200 150 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 160 190 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 160 150 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 190 210 0 1 {name=g3 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 160 210 0 0 {name=g4 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 170 250 0 0 {name=g5 lab=QP[7:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 150 250 0 0 {name=g6 lab=QP[7:0] pinnumber=1}
C {custom_devs/opin.sym} 170 270 0 0 {name=g7 lab=QN[7:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 150 270 0 0 {name=g8 lab=QN[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 170 0 1 {name=g9 lab=D[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 170 0 0 {name=g10 lab=D[7:0] pinnumber=0}
C {custom_devs/lab_pin2.sym} 430 280 0 0 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 220 0 0 {\{name=g2 lab=D[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 240 0 0 {\{name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 260 0 0 {\{name=g4 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 240 0 1 {\{name=g6 lab=QP[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 260 0 1 {\{name=g7 lab=QN[7:0] pinnumber=1}
C {km_lib/sym/KM_CNTR8D.sym} 450 190 0 0 {name=X1}
C {custom_devs/lab1_pin.sym} 670 220 0 1 {\{name=g6 lab=LD pinnumber=1}
C {custom_devs/opin.sym} 170 290 0 0 {name=g11 lab=LD pinnumber=0}
C {custom_devs/lab1_pin.sym} 150 290 0 0 {name=g12 lab=LD pinnumber=1}
