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
N 960 670 980 670 {lab=SLCT}
C {custom_devs/lab1_pin.sym} 960 670 0 0 {name=g1 lab=SLCT pinnumber=1}
N 1110 760 1110 670 {lab=SLCTN}
N 1040 670 1110 670 {lab=SLCTN}
C {custom_devs/lab1_pin.sym} 1110 715 0 1 {name=g2 lab=SLCTN pinnumber=1}
N 970 690 980 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 690 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 1080 830 1090 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1080 830 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 1070 790 1090 790 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 1070 790 0 0 {name=g5 lab=A[23:0] pinnumber=1}
N 1070 810 1090 810 {lab=B[23:0]}
C {custom_devs/lab1_pin.sym} 1070 810 0 0 {name=g6 lab=B[23:0] pinnumber=1}
N 1150 800 1170 800 {lab=O[23:0]}
C {custom_devs/lab1_pin.sym} 1170 800 0 1 {name=g7 lab=O[23:0] pinnumber=1}
N 750 720 770 720 {lab=SLCT}
C {custom_devs/lab1_pin.sym} 770 720 0 1 {name=g8 lab=SLCT pinnumber=1}
N 750 630 770 630 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 770 630 0 1 {name=g9 lab=VDD,VSS pinnumber=1}
N 750 660 770 660 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 770 660 0 1 {name=g10 lab=A[23:0] pinnumber=1}
N 730 750 750 750 {lab=O[23:0]}
C {custom_devs/lab1_pin.sym} 730 750 0 0 {name=g11 lab=O[23:0] pinnumber=1}
N 750 690 770 690 {lab=B[23:0]}
C {custom_devs/lab1_pin.sym} 770 690 0 1 {name=g12 lab=B[23:0] pinnumber=1}
C {diglib28/sym/INV20_1X1.sym} 980 640 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 750 720 0 0 {name=g13 lab=SLCT pinnumber=0}
C {km_lib/sym/KM_MXB4_3X1.sym} 1090 760 0 0 {name=MUX[23:0] spiceprefix=X}
C {custom_devs/ipin.sym} 750 630 0 0 {name=g14 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 750 660 0 0 {name=g15 lab=A[23:0] pinnumber=0}
C {custom_devs/opin.sym} 750 750 0 0 {name=g16 lab=O[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 750 690 0 0 {name=g17 lab=B[23:0] pinnumber=0}
C {custom_devs/title.sym} 810 550 0 0 {name=l1 author="Kenneth Martin"}
