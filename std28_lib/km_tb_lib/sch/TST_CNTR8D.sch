v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 210 230 240 230 {lab=CLK}
N 210 190 250 190 {lab=VDD,VSS}
N 210 250 240 250 {lab=INIT}
N 200 310 220 310 {lab=QP[7:0]}
N 200 330 220 330 {lab=QN[7:0]}
N 210 210 240 210 {lab=D[7:0]}
N 430 370 450 370 {lab=VDD,VSS}
N 430 310 450 310 {lab=D[7:0]}
N 430 330 450 330 {lab=INIT}
N 430 350 450 350 {lab=CLK}
N 650 330 670 330 {lab=QP[7:0]}
N 650 350 670 350 {lab=QN[7:0]}
N 650 310 670 310 {lab=LD}
N 200 350 220 350 {lab=LD}
C {custom_devs/title.sym} 190 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g3 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g4 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 220 310 0 0 {name=g5 lab=QP[7:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 310 0 0 {name=g6 lab=QP[7:0] pinnumber=1}
C {custom_devs/opin.sym} 220 330 0 0 {name=g7 lab=QN[7:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 330 0 0 {name=g8 lab=QN[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g9 lab=D[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g10 lab=D[7:0] pinnumber=0}
C {custom_devs/lab_pin2.sym} 430 370 0 0 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 310 0 0 {\{name=g2 lab=D[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 330 0 0 {\{name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 350 0 0 {\{name=g4 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 330 0 1 {\{name=g6 lab=QP[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 350 0 1 {\{name=g7 lab=QN[7:0] pinnumber=1}
C {km_lib/sym/KM_CNTR8D.sym} 450 280 0 0 {name=X1}
C {custom_devs/lab1_pin.sym} 670 310 0 1 {\{name=g6 lab=LD pinnumber=1}
C {custom_devs/opin.sym} 220 350 0 0 {name=g11 lab=LD pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 350 0 0 {name=g12 lab=LD pinnumber=1}
