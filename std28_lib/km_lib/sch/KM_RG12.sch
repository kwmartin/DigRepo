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
N 990 790 1010 790 {lab=INIT}
C {custom_devs/lab1_pin.sym} 990 790 0 0 {name=g1 lab=INIT pinnumber=1}
N 990 770 1010 770 {lab=D[11:0]}
C {custom_devs/lab1_pin.sym} 990 770 0 0 {name=g2 lab=D[11:0] pinnumber=1}
N 1090 770 1110 770 {lab=QP[11:0]}
C {custom_devs/lab1_pin.sym} 1110 770 0 1 {name=g3 lab=QP[11:0] pinnumber=1}
N 1000 830 1010 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1000 830 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 990 810 1010 810 {lab=CLK}
C {custom_devs/lab1_pin.sym} 990 810 0 0 {name=g5 lab=CLK pinnumber=1}
N 760 640 780 640 {lab=CLK}
C {custom_devs/lab1_pin.sym} 780 640 0 1 {name=g6 lab=CLK pinnumber=1}
N 1100 590 1120 590 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1120 590 0 1 {name=g7 lab=CLKB pinnumber=1}
N 1020 590 1040 590 {lab=CLK}
C {custom_devs/lab1_pin.sym} 1020 590 0 0 {name=g8 lab=CLK pinnumber=1}
N 1030 610 1040 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1030 610 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 760 550 780 550 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 780 550 0 1 {name=g10 lab=VDD,VSS pinnumber=1}
N 760 580 780 580 {lab=D[11:0]}
C {custom_devs/lab1_pin.sym} 780 580 0 1 {name=g11 lab=D[11:0] pinnumber=1}
N 740 670 760 670 {lab=QP[11:0]}
C {custom_devs/lab1_pin.sym} 740 670 0 0 {name=g12 lab=QP[11:0] pinnumber=1}
N 760 610 780 610 {lab=INIT}
C {custom_devs/lab1_pin.sym} 780 610 0 1 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/title.sym} 810 470 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 760 640 0 0 {name=g14 lab=CLK pinnumber=0}
C {diglib28/sym/RG_3X1.sym} 1010 740 0 0 {name=RG[11:0] spiceprefix=X}
C {diglib28/sym/BUF8_1X1.sym} 1040 560 0 0 {name=BUF_1 spiceprefix=X}
C {custom_devs/ipin.sym} 760 550 0 0 {name=g15 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 760 580 0 0 {name=g16 lab=D[11:0] pinnumber=0}
C {custom_devs/opin.sym} 760 670 0 0 {name=g17 lab=QP[11:0] pinnumber=1}
C {custom_devs/ipin.sym} 760 610 0 0 {name=g18 lab=INIT pinnumber=0}
