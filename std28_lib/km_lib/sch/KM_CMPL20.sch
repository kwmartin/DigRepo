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
N 600 610 620 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 620 610 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 600 640 620 640 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 620 640 0 1 {name=g2 lab=INVRT pinnumber=1}
N 600 670 620 670 {lab=IN[19:0]}
C {custom_devs/lab1_pin.sym} 620 670 0 1 {name=g3 lab=IN[19:0] pinnumber=1}
N 590 700 600 700 {lab=OUT[19:0]}
C {custom_devs/lab1_pin.sym} 590 700 0 0 {name=g4 lab=OUT[19:0] pinnumber=1}
N 1060 650 1130 650 {lab=INVRTN}
N 1130 730 1130 650 {lab=INVRTN}
C {custom_devs/lab1_pin.sym} 1130 690 0 1 {name=g5 lab=INVRTN pinnumber=1}
N 1170 770 1190 770 {lab=OUT[19:0]}
C {custom_devs/lab1_pin.sym} 1190 770 0 1 {name=g6 lab=OUT[19:0] pinnumber=1}
N 1100 800 1110 800 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1100 800 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 850 760 870 760 {lab=IN[19:0]}
N 870 760 940 760 {lab=IN[19:0]}
N 870 810 1010 810 {lab=IN[19:0]}
N 1010 810 1010 780 {lab=IN[19:0]}
N 1010 780 1110 780 {lab=IN[19:0]}
N 870 810 870 760 {lab=IN[19:0]}
C {custom_devs/lab1_pin.sym} 850 760 0 0 {name=g8 lab=IN[19:0] pinnumber=1}
N 930 780 940 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 820 0 1 {name=g9 lab=VDD,VSS pinnumber=1}
N 990 670 1000 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 990 670 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1000 760 1110 760 {lab=INN[19:0]}
C {custom_devs/lab1_wire.sym} 1100 760 0 0 {name=g11 lab=INN[19:0] pinnumber=1}
N 980 650 1000 650 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 980 650 0 0 {name=g12 lab=INVRT pinnumber=1}
C {custom_devs/title.sym} 650 530 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 600 610 0 0 {name=g13 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 600 670 0 0 {name=g14 lab=IN[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 600 640 0 0 {name=g15 lab=INVRT pinnumber=0}
C {custom_devs/opin.sym} 600 700 0 0 {name=g16 lab=OUT[19:0] pinnumber=1}
C {diglib28/sym/INV20_1X1.sym} 1000 620 0 0 {name=BUF_1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 940 730 0 0 {name=INV[19:0] spiceprefix=X}
C {km_lib/sym/KM_MXB4_3X1.sym} 1110 730 0 0 {name=MUX[19:0] spiceprefix=X}
N 930 780 930 820 {lab=VDD,VSS}
