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
N 980 830 1050 830 {lab=ZERO}
N 930 930 980 930 {lab=ZERO}
N 980 930 980 830 {lab=ZERO}
C {custom_devs/lab1_pin.sym} 980 880 0 1 {name=g1 lab=ZERO pinnumber=1}
N 1040 850 1050 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 880 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 860 830 870 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 860 830 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 1090 820 1110 820 {lab=Q[23:0]}
C {custom_devs/lab1_pin.sym} 1110 820 0 1 {name=g4 lab=Q[23:0] pinnumber=1}
N 850 810 870 810 {lab=D[23:0]}
C {custom_devs/lab1_pin.sym} 850 810 0 0 {name=g5 lab=D[23:0] pinnumber=1}
N 930 810 1050 810 {lab=DN[23:0]}
C {custom_devs/lab1_wire.sym} 1020 810 0 0 {name=g6 lab=DN[23:0] pinnumber=1}
N 860 950 870 950 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 860 950 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 850 930 870 930 {lab=ONE}
C {custom_devs/lab1_pin.sym} 850 930 0 0 {name=g8 lab=ONE pinnumber=1}
N 630 770 650 770 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 650 770 0 1 {name=g9 lab=VDD,VSS pinnumber=1}
N 630 800 650 800 {lab=D[23:0]}
C {custom_devs/lab1_pin.sym} 650 800 0 1 {name=g10 lab=D[23:0] pinnumber=1}
N 610 860 630 860 {lab=Q[23:0]}
C {custom_devs/lab1_pin.sym} 610 860 0 0 {name=g11 lab=Q[23:0] pinnumber=1}
N 630 830 650 830 {lab=ONE}
C {custom_devs/lab1_pin.sym} 650 830 0 1 {name=g12 lab=ONE pinnumber=1}
C {diglib28/sym/NOR2_2X1.sym} 1050 790 0 0 {name=GT[23:0] spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 870 780 0 0 {name=BUF[23:0] spiceprefix=X}
C {diglib28/sym/INV20_1X1.sym} 870 900 0 0 {name=INV1 spiceprefix=X}
C {custom_devs/ipin.sym} 630 770 0 0 {name=g13 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 630 800 0 0 {name=g14 lab=D[23:0] pinnumber=0}
C {custom_devs/opin.sym} 630 860 0 0 {name=g15 lab=Q[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 630 830 0 0 {name=g16 lab=ONE pinnumber=0}
N 1040 850 1040 880 {lab=VDD,VSS}
C {custom_devs/title.sym} 690 690 0 0 {name=l1 author="Kenneth Martin"}
