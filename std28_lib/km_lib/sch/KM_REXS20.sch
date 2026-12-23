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
N 440 270 450 270 {lab=VDD,VSS}
N 430 250 450 250 {lab=CLK}
N 180 170 200 170 {lab=VDD,VSS}
N 180 200 200 200 {lab=IN_[19:0]}
N 160 320 180 320 {lab=QP[19:0]}
N 180 290 200 290 {lab=CLK}
N 160 350 180 350 {lab=QN[19:0]}
N 180 260 200 260 {lab=INIT}
N 800 190 820 190 {lab=QP[19:0]}
N 800 210 820 210 {lab=QN[19:0]}
N 180 230 200 230 {lab=SET_[19:0]}
N 510 250 700 250 {lab=CLKBF}
N 690 270 700 270 {lab=VDD,VSS}
N 680 230 700 230 {lab=SET_[19:0]}
N 680 210 700 210 {lab=INIT}
N 680 190 700 190 {lab=IN_[19:0]}
C {custom_devs/lab_pin2.sym} 440 270 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 250 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 200 170 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 200 0 1 {name=g4 lab=IN_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 320 0 0 {name=g5 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 290 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 350 0 0 {name=g7 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 260 0 1 {name=g8 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 190 0 1 {name=g9 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 210 0 1 {name=g10 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 230 0 1 {name=g11 lab=SET_[19:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 250 0 0 {name=g12 lab=CLKBF pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 270 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 230 0 0 {name=g14 lab=SET_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 210 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 190 0 0 {name=g16 lab=IN_[19:0] pinnumber=1}
C {custom_devs/title.sym} 220 90 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF16_1X1.sym} 450 220 0 0 {name=CKBFR spiceprefix=X}
C {km_lib/sym/KM_DEX_4X2.sym} 700 160 0 0 {name=DEX_[19:0] spiceprefix=X}
C {custom_devs/ipin.sym} 180 170 0 0 {name=g17 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 180 200 0 0 {name=g18 lab=IN_[19:0] pinnumber=0}
C {custom_devs/opin.sym} 180 320 0 0 {name=g19 lab=QP[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 180 290 0 0 {name=g20 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 180 350 0 0 {name=g21 lab=QN[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 180 260 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 180 230 0 0 {name=g23 lab=SET_[19:0] pinnumber=0}
