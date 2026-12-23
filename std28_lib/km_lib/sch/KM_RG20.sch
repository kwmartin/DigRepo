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
N 990 840 1010 840 {lab=INITB}
N 990 820 1010 820 {lab=D[19:0]}
N 1090 820 1110 820 {lab=QP[19:0]}
N 1000 880 1010 880 {lab=VDD,VSS}
N 990 860 1010 860 {lab=CLKB}
N 760 690 780 690 {lab=CLK}
N 1000 640 1020 640 {lab=CLK}
N 1010 660 1020 660 {lab=VDD,VSS}
N 1080 640 1100 640 {lab=CLKB}
N 760 600 780 600 {lab=VDD,VSS}
N 760 630 780 630 {lab=D[19:0]}
N 740 720 760 720 {lab=QP[19:0]}
N 760 660 780 660 {lab=INIT}
N 1000 720 1020 720 {lab=INIT}
N 1010 740 1020 740 {lab=VDD,VSS}
N 1080 720 1100 720 {lab=INITB}
C {custom_devs/lab1_pin.sym} 990 840 0 0 {name=g1 lab=INITB pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 820 0 0 {name=g2 lab=D[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 820 0 1 {name=g3 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1000 880 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 860 0 0 {name=g5 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 690 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 640 0 0 {name=g7 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 660 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 640 0 1 {name=g9 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 600 0 1 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 630 0 1 {name=g11 lab=D[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 720 0 0 {name=g12 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 660 0 1 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 760 690 0 0 {name=g14 lab=CLK pinnumber=0}
C {diglib28/sym/RG_3X1.sym} 1010 790 0 0 {name=RG[19:0] spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 1020 610 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 760 600 0 0 {name=g15 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 760 630 0 0 {name=g16 lab=D[19:0] pinnumber=0}
C {custom_devs/opin.sym} 760 720 0 0 {name=g17 lab=QP[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 760 660 0 0 {name=g18 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 810 520 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1000 720 0 0 {name=g19 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 740 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 720 0 1 {name=g21 lab=INITB pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 1020 690 0 0 {name=BUF_1 spiceprefix=X}
