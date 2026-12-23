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
N 390 360 410 360 {lab=INIT}
N 390 340 410 340 {lab=D[16:0]}
N 490 340 510 340 {lab=QP[16:0]}
N 400 400 410 400 {lab=VDD,VSS}
N 390 380 410 380 {lab=CLKB}
N 160 270 180 270 {lab=CLK}
N 400 220 420 220 {lab=CLK}
N 410 240 420 240 {lab=VDD,VSS}
N 480 220 500 220 {lab=CLKB}
N 160 180 180 180 {lab=VDD,VSS}
N 160 210 180 210 {lab=D[16:0]}
N 140 300 160 300 {lab=QP[16:0]}
N 160 240 180 240 {lab=INIT}
C {custom_devs/lab1_pin.sym} 390 360 0 0 {name=g1 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 340 0 0 {name=g2 lab=D[16:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 340 0 1 {name=g3 lab=QP[16:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 400 400 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 380 0 0 {name=g5 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 270 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 220 0 0 {name=g7 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 410 240 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 220 0 1 {name=g9 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 210 0 1 {name=g11 lab=D[16:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 300 0 0 {name=g12 lab=QP[16:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 240 0 1 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 160 270 0 0 {name=g14 lab=CLK pinnumber=0}
C {diglib28/sym/REG_3X1.sym} 410 310 0 0 {name=REG[16:0]}
C {diglib28/sym/BUF20_1X1.sym} 420 190 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 160 180 0 0 {name=g15 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 160 210 0 0 {name=g16 lab=D[16:0] pinnumber=0}
C {custom_devs/opin.sym} 160 300 0 0 {name=g17 lab=QP[16:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 240 0 0 {name=g18 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 210 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 180 180 0 1 {name=g20 lab=VDD,VSS pinnumber=1}
