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
N 850 740 860 740 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 850 740 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 840 720 860 720 {lab=CLK}
C {custom_devs/lab1_pin.sym} 840 720 0 0 {name=g2 lab=CLK pinnumber=1}
N 920 720 1110 720 {lab=CLKBF}
C {custom_devs/lab1_wire.sym} 1015 720 0 0 {name=g3 lab=CLKBF pinnumber=1}
N 620 640 640 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 640 640 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 620 670 640 670 {lab=D[15:0]}
C {custom_devs/lab1_pin.sym} 640 670 0 1 {name=g5 lab=D[15:0] pinnumber=1}
N 600 760 620 760 {lab=QP[15:0]}
C {custom_devs/lab1_pin.sym} 600 760 0 0 {name=g6 lab=QP[15:0] pinnumber=1}
N 620 730 640 730 {lab=CLK}
C {custom_devs/lab1_pin.sym} 640 730 0 1 {name=g7 lab=CLK pinnumber=1}
N 600 790 620 790 {lab=QN[15:0]}
C {custom_devs/lab1_pin.sym} 600 790 0 0 {name=g8 lab=QN[15:0] pinnumber=1}
N 620 700 640 700 {lab=RST}
C {custom_devs/lab1_pin.sym} 640 700 0 1 {name=g9 lab=RST pinnumber=1}
N 1190 680 1210 680 {lab=QP[15:0]}
C {custom_devs/lab1_pin.sym} 1210 680 0 1 {name=g10 lab=QP[15:0] pinnumber=1}
N 1090 700 1110 700 {lab=RST}
C {custom_devs/lab1_pin.sym} 1090 700 0 0 {name=g11 lab=RST pinnumber=1}
N 1090 680 1110 680 {lab=D[15:0]}
C {custom_devs/lab1_pin.sym} 1090 680 0 0 {name=g12 lab=D[15:0] pinnumber=1}
N 1190 700 1210 700 {lab=QN[15:0]}
C {custom_devs/lab1_pin.sym} 1210 700 0 1 {name=g13 lab=QN[15:0] pinnumber=1}
N 1100 740 1110 740 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1100 740 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 670 560 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF8_1X1.sym} 860 690 0 0 {name=CKBFR spiceprefix=X}
C {diglib28/sym/DR_3X2.sym} 1110 650 0 0 {name=D_[15:0] spiceprefix=X}
C {custom_devs/ipin.sym} 620 640 0 0 {name=g15 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 620 670 0 0 {name=g16 lab=D[15:0] pinnumber=0}
C {custom_devs/opin.sym} 620 760 0 0 {name=g17 lab=QP[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 620 730 0 0 {name=g18 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 620 790 0 0 {name=g19 lab=QN[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 620 700 0 0 {name=g20 lab=RST pinnumber=0}
