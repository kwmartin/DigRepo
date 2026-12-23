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
C {custom_devs/lab_pin2.sym} 770 830 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 760 810 780 810 {lab=CLK}
C {custom_devs/lab1_pin.sym} 760 810 0 0 {name=g2 lab=CLK pinnumber=1}
N 1010 790 1030 790 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1010 790 0 0 {name=g3 lab=VSS pinnumber=1}
N 530 730 550 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 550 730 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 530 760 550 760 {lab=IN_[17:0]}
C {custom_devs/lab1_pin.sym} 550 760 0 1 {name=g5 lab=IN_[17:0] pinnumber=1}
N 510 850 530 850 {lab=QP[17:0]}
C {custom_devs/lab1_pin.sym} 510 850 0 0 {name=g6 lab=QP[17:0] pinnumber=1}
N 530 820 550 820 {lab=CLK}
C {custom_devs/lab1_pin.sym} 550 820 0 1 {name=g7 lab=CLK pinnumber=1}
N 510 880 530 880 {lab=QN[17:0]}
C {custom_devs/lab1_pin.sym} 510 880 0 0 {name=g8 lab=QN[17:0] pinnumber=1}
N 530 790 550 790 {lab=INIT}
C {custom_devs/lab1_pin.sym} 550 790 0 1 {name=g9 lab=INIT pinnumber=1}
N 1130 750 1150 750 {lab=QP[17:0]}
C {custom_devs/lab1_pin.sym} 1150 750 0 1 {name=g10 lab=QP[17:0] pinnumber=1}
N 1130 770 1150 770 {lab=QN[17:0]}
C {custom_devs/lab1_pin.sym} 1150 770 0 1 {name=g11 lab=QN[17:0] pinnumber=1}
N 840 810 1030 810 {lab=CLKBF}
C {custom_devs/lab1_wire.sym} 935 810 0 0 {name=g12 lab=CLKBF pinnumber=1}
N 1020 830 1030 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1020 830 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
N 1010 770 1030 770 {lab=INIT}
C {custom_devs/lab1_pin.sym} 1010 770 0 0 {name=g14 lab=INIT pinnumber=1}
N 1010 750 1030 750 {lab=IN_[17:0]}
C {custom_devs/lab1_pin.sym} 1010 750 0 0 {name=g15 lab=IN_[17:0] pinnumber=1}
C {custom_devs/title.sym} 580 650 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF8_1X1.sym} 780 780 0 0 {name=CKBFR spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 1030 720 0 0 {name=DX_[17:0] spiceprefix=X}
C {custom_devs/ipin.sym} 530 730 0 0 {name=g16 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 530 760 0 0 {name=g17 lab=IN_[17:0] pinnumber=0}
C {custom_devs/opin.sym} 530 850 0 0 {name=g18 lab=QP[17:0] pinnumber=1}
C {custom_devs/ipin.sym} 530 820 0 0 {name=g19 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 530 880 0 0 {name=g20 lab=QN[17:0] pinnumber=1}
C {custom_devs/ipin.sym} 530 790 0 0 {name=g21 lab=INIT pinnumber=0}
