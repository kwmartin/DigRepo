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
N 990 840 1010 840 {lab=INIT}
N 990 820 1010 820 {lab=D[15:0]}
N 1090 820 1110 820 {lab=QP[15:0]}
N 1000 880 1010 880 {lab=VDD,VSS}
N 990 860 1010 860 {lab=CLK}
N 760 870 780 870 {lab=CLK}
N 760 780 780 780 {lab=VDD,VSS}
N 760 810 780 810 {lab=D[15:0]}
N 740 900 760 900 {lab=QP[15:0]}
N 760 840 780 840 {lab=INIT}
C {custom_devs/lab1_pin.sym} 990 840 0 0 {name=g1 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 820 0 0 {name=g2 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 820 0 1 {name=g3 lab=QP[15:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1000 880 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 860 0 0 {name=g5 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 870 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 780 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 810 0 1 {name=g8 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 900 0 0 {name=g9 lab=QP[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 840 0 1 {name=g10 lab=INIT pinnumber=1}
C {custom_devs/title.sym} 810 700 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 760 870 0 0 {name=g11 lab=CLK pinnumber=0}
C {diglib28/sym/REG_3X1.sym} 1010 790 0 0 {name=RG[15:0] spiceprefix=X}
C {custom_devs/ipin.sym} 760 780 0 0 {name=g12 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 760 810 0 0 {name=g13 lab=D[15:0] pinnumber=0}
C {custom_devs/opin.sym} 760 900 0 0 {name=g14 lab=QP[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 760 840 0 0 {name=g15 lab=INIT pinnumber=0}
