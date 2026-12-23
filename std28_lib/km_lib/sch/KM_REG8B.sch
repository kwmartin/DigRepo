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
N 1110 780 1120 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1110 780 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 770 760 790 760 {lab=CLK}
C {custom_devs/lab1_pin.sym} 770 760 0 0 {name=g2 lab=CLK pinnumber=1}
N 780 780 790 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 780 780 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 850 760 1120 760 {lab=CLKBF}
C {custom_devs/lab1_wire.sym} 960 760 0 0 {name=g4 lab=CLKBF pinnumber=1}
N 1100 740 1120 740 {lab=D0_[7:0]}
C {custom_devs/lab1_pin.sym} 1100 740 0 0 {name=g5 lab=D0_[7:0] pinnumber=1}
N 1100 720 1120 720 {lab=INIT}
C {custom_devs/lab1_pin.sym} 1100 720 0 0 {name=g6 lab=INIT pinnumber=1}
N 1100 700 1120 700 {lab=D[7:0]}
C {custom_devs/lab1_pin.sym} 1100 700 0 0 {name=g7 lab=D[7:0] pinnumber=1}
N 1220 700 1240 700 {lab=QP[7:0]}
C {custom_devs/lab1_pin.sym} 1240 700 0 1 {name=g8 lab=QP[7:0] pinnumber=1}
N 1220 720 1240 720 {lab=QN[7:0]}
C {custom_devs/lab1_pin.sym} 1240 720 0 1 {name=g9 lab=QN[7:0] pinnumber=1}
N 550 680 570 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 570 680 0 1 {name=g10 lab=VDD,VSS pinnumber=1}
N 550 710 570 710 {lab=D[7:0]}
C {custom_devs/lab1_pin.sym} 570 710 0 1 {name=g11 lab=D[7:0] pinnumber=1}
N 530 830 550 830 {lab=QP[7:0]}
C {custom_devs/lab1_pin.sym} 530 830 0 0 {name=g12 lab=QP[7:0] pinnumber=1}
N 550 800 570 800 {lab=CLK}
C {custom_devs/lab1_pin.sym} 570 800 0 1 {name=g13 lab=CLK pinnumber=1}
N 530 860 550 860 {lab=QN[7:0]}
C {custom_devs/lab1_pin.sym} 530 860 0 0 {name=g14 lab=QN[7:0] pinnumber=1}
N 550 770 570 770 {lab=INIT}
C {custom_devs/lab1_pin.sym} 570 770 0 1 {name=g15 lab=INIT pinnumber=1}
N 550 740 570 740 {lab=D0_[7:0]}
C {custom_devs/lab1_pin.sym} 570 740 0 1 {name=g16 lab=D0_[7:0] pinnumber=1}
C {custom_devs/title.sym} 610 600 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF4_1X1.sym} 790 730 0 0 {name=BUF_1 spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 1120 670 0 0 {name=DFF[7:0] spiceprefix=X}
C {custom_devs/ipin.sym} 550 680 0 0 {name=g17 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 550 710 0 0 {name=g18 lab=D[7:0] pinnumber=0}
C {custom_devs/opin.sym} 550 830 0 0 {name=g19 lab=QP[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 550 800 0 0 {name=g20 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 550 860 0 0 {name=g21 lab=QN[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 550 770 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 550 740 0 0 {name=g23 lab=D0_[7:0] pinnumber=0}
