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
N 470 320 480 320 {lab=VDD,VSS}
N 460 300 480 300 {lab=CLK}
N 210 220 230 220 {lab=VDD,VSS}
N 210 250 230 250 {lab=IN_[19:0]}
N 190 370 210 370 {lab=QP[19:0]}
N 210 340 230 340 {lab=CLK}
N 190 400 210 400 {lab=QN[19:0]}
N 210 310 230 310 {lab=INIT}
N 830 240 850 240 {lab=QP[19:0]}
N 830 260 850 260 {lab=QN[19:0]}
N 210 280 230 280 {lab=SET_[19:0]}
N 540 300 730 300 {lab=CLKBF}
N 720 320 730 320 {lab=VDD,VSS}
N 710 280 730 280 {lab=SET_[19:0]}
N 710 260 730 260 {lab=INIT}
N 710 240 730 240 {lab=IN_[19:0]}
C {custom_devs/lab_pin2.sym} 470 320 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 300 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 220 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g4 lab=IN_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 370 0 0 {name=g5 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 340 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 400 0 0 {name=g7 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 310 0 1 {name=g8 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 240 0 1 {name=g9 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 260 0 1 {name=g10 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 280 0 1 {name=g11 lab=SET_[19:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 300 0 0 {name=g12 lab=CLKBF pinnumber=1}
C {custom_devs/lab_pin2.sym} 720 320 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 280 0 0 {name=g14 lab=SET_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 260 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 240 0 0 {name=g16 lab=IN_[19:0] pinnumber=1}
C {custom_devs/title.sym} 250 140 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF8_1X1.sym} 480 270 0 0 {name=CKBFR spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 730 210 0 0 {name=DX_[19:0] spiceprefix=X}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g17 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g18 lab=IN_[19:0] pinnumber=0}
C {custom_devs/opin.sym} 210 370 0 0 {name=g19 lab=QP[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 340 0 0 {name=g20 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 210 400 0 0 {name=g21 lab=QN[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g23 lab=SET_[19:0] pinnumber=0}
