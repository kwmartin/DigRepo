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
N 440 200 460 200 {lab=FRQ[35:0]}
N 430 240 460 240 {lab=CLK}
N 450 260 460 260 {lab=VDD,VSS}
N 430 220 460 220 {lab=INIT}
N 150 270 170 270 {lab=X[23:0]}
N 160 170 180 170 {lab=VDD,VSS}
N 160 190 180 190 {lab=FRQ[35:0]}
N 160 230 180 230 {lab=CLK}
N 160 210 180 210 {lab=INIT}
N 570 220 590 220 {lab=ACM[23:0]}
N 430 360 460 360 {lab=CLK}
N 450 380 460 380 {lab=VDD,VSS}
N 430 340 460 340 {lab=INIT}
N 440 320 460 320 {lab=ACM[23:0]}
N 570 320 590 320 {lab=X[23:0]}
N 570 340 590 340 {lab=Y[23:0]}
N 150 300 170 300 {lab=Y[23:0]}
C {custom_devs/title.sym} 230 80 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 440 200 0 0 {name=g1 lab=FRQ[35:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 240 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 450 260 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 220 0 0 {name=g4 lab=INIT pinnumber=1}
C {km_lib/sym/ACCUM6.sym} 460 170 0 0 {name=ACCM0 circuit=subcirc}
C {custom_devs/lab1_pin.sym} 150 270 0 0 {name=g33 lab=X[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 190 0 1 {name=g47 lab=FRQ[35:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 230 0 1 {name=g48 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 210 0 1 {name=g49 lab=INIT pinnumber=1}
C {custom_devs/opin.sym} 170 270 0 0 {name=g51 lab=X[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 170 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 160 190 0 0 {name=g53 lab=FRQ[35:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 230 0 0 {name=g54 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 160 210 0 0 {name=g55 lab=INIT pinnumber=0}
C {custom_devs/lab1_pin.sym} 590 220 0 1 {name=g8 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 170 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/CORDIC6.sym} 460 290 0 0 {name=QD_DDFS circuit=subcirc}
C {custom_devs/lab1_pin.sym} 430 360 0 0 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 450 380 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 340 0 0 {name=g9 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 320 0 0 {name=g10 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 320 0 1 {name=g11 lab=X[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 340 0 1 {name=g12 lab=Y[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 300 0 0 {name=g13 lab=Y[23:0] pinnumber=1}
C {custom_devs/opin.sym} 170 300 0 0 {name=g14 lab=Y[23:0] pinnumber=1}
