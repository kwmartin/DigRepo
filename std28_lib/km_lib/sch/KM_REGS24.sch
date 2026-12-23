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
N 770 830 780 830 {lab=VDD,VSS}
N 760 810 780 810 {lab=CLK}
N 510 730 530 730 {lab=VDD,VSS}
N 510 760 530 760 {lab=IN_[23:0]}
N 490 880 510 880 {lab=QP[23:0]}
N 510 850 530 850 {lab=CLK}
N 490 910 510 910 {lab=QN[23:0]}
N 510 820 530 820 {lab=INIT}
N 1130 750 1150 750 {lab=QP[23:0]}
N 1130 770 1150 770 {lab=QN[23:0]}
N 510 790 530 790 {lab=SET_[23:0]}
N 840 810 1030 810 {lab=CLKBF}
N 1020 830 1030 830 {lab=VDD,VSS}
N 1010 790 1030 790 {lab=SET_[23:0]}
N 1010 770 1030 770 {lab=INIT}
N 1010 750 1030 750 {lab=IN_[23:0]}
C {custom_devs/lab_pin2.sym} 770 830 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 810 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 730 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 760 0 1 {name=g4 lab=IN_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 880 0 0 {name=g5 lab=QP[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 850 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 910 0 0 {name=g7 lab=QN[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 820 0 1 {name=g8 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 750 0 1 {name=g9 lab=QP[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 770 0 1 {name=g10 lab=QN[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 790 0 1 {name=g11 lab=SET_[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 900 810 0 0 {name=g12 lab=CLKBF pinnumber=1}
C {custom_devs/lab_pin2.sym} 1020 830 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1010 790 0 0 {name=g14 lab=SET_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1010 770 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1010 750 0 0 {name=g16 lab=IN_[23:0] pinnumber=1}
C {custom_devs/title.sym} 550 650 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF16_1X1.sym} 780 780 0 0 {name=CKBFR spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 1030 720 0 0 {name=DX_[23:0] spiceprefix=X}
C {custom_devs/ipin.sym} 510 730 0 0 {name=g17 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 510 760 0 0 {name=g18 lab=IN_[23:0] pinnumber=0}
C {custom_devs/opin.sym} 510 880 0 0 {name=g19 lab=QP[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 510 850 0 0 {name=g20 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 510 910 0 0 {name=g21 lab=QN[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 510 820 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 510 790 0 0 {name=g23 lab=SET_[23:0] pinnumber=0}
