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
N 720 750 740 750 {lab=VDD,VSS}
N 720 780 740 780 {lab=D[19:0]}
N 700 870 720 870 {lab=QP[19:0]}
N 720 840 740 840 {lab=CLK}
N 700 900 720 900 {lab=QN[19:0]}
N 720 810 740 810 {lab=RST}
N 1050 790 1070 790 {lab=QP[19:0]}
N 950 830 970 830 {lab=CLK}
N 950 810 970 810 {lab=RST}
N 950 790 970 790 {lab=D[19:0]}
N 1050 810 1070 810 {lab=QN[19:0]}
N 960 850 970 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 750 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 780 0 1 {name=g2 lab=D[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 870 0 0 {name=g3 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 840 0 1 {name=g4 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 900 0 0 {name=g5 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 810 0 1 {name=g6 lab=RST pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 790 0 1 {name=g7 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 830 0 0 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 810 0 0 {name=g9 lab=RST pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 790 0 0 {name=g10 lab=D[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 810 0 1 {name=g11 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 850 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 770 670 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/DR_3X2.sym} 970 760 0 0 {name=D_[19:0] spiceprefix=X}
C {custom_devs/ipin.sym} 720 750 0 0 {name=g13 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 720 780 0 0 {name=g14 lab=D[19:0] pinnumber=0}
C {custom_devs/opin.sym} 720 870 0 0 {name=g15 lab=QP[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 720 840 0 0 {name=g16 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 720 900 0 0 {name=g17 lab=QN[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 720 810 0 0 {name=g18 lab=RST pinnumber=0}
C {diglib28/sym/TLDR_5X2.sym} 980 890 0 0 {name=X1 spiceprefix=X circuit=sync MODEL=DG_TLDR_5X2}
C {diglib28/sym/TDR_5X2.sym} 1150 900 0 0 {name=X2 spiceprefix=X circuit=sync MODEL=DG_TLDR_5X2}
C {diglib28/sym/TLDER_5X2.sym} 1270 900 0 0 {name=X3 spiceprefix=X circuit=sync MODEL=DG_TLDER_5X2}
C {cstmdig28/sym/DLUR_6X2.sym} 1390 900 0 0 {name=X4 spiceprefix=X circuit=sync MODEL=DG_DLUR_6X2}
