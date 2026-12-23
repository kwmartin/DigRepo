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
N 600 600 620 600 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 620 600 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 600 630 620 630 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 620 630 0 1 {name=g2 lab=INVRT pinnumber=1}
N 600 660 620 660 {lab=IN[19:0]}
C {custom_devs/lab1_pin.sym} 620 660 0 1 {name=g3 lab=IN[19:0] pinnumber=1}
N 590 690 600 690 {lab=OUT[19:0]}
C {custom_devs/lab1_pin.sym} 590 690 0 0 {name=g4 lab=OUT[19:0] pinnumber=1}
N 1060 640 1130 640 {lab=INVRTN}
N 1130 730 1130 640 {lab=INVRTN}
C {custom_devs/lab1_pin.sym} 1130 685 0 1 {name=g5 lab=INVRTN pinnumber=1}
N 1170 770 1460 770 {lab=MX[19:0]}
C {custom_devs/lab1_wire.sym} 1320 770 0 0 {name=g6 lab=MX[19:0] pinnumber=1}
N 1100 800 1110 800 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1100 800 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 850 760 870 760 {lab=IN[19:0]}
N 870 760 940 760 {lab=IN[19:0]}
N 1010 810 1010 780 {lab=IN[19:0]}
N 1010 780 1110 780 {lab=IN[19:0]}
N 870 810 870 760 {lab=IN[19:0]}
N 870 810 1010 810 {lab=IN[19:0]}
C {custom_devs/lab1_pin.sym} 850 760 0 0 {name=g8 lab=IN[19:0] pinnumber=1}
N 930 780 940 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 820 0 1 {name=g9 lab=VDD,VSS pinnumber=1}
N 990 660 1000 660 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 990 660 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1000 760 1110 760 {lab=INN[19:0]}
C {custom_devs/lab1_wire.sym} 1100 760 0 0 {name=g11 lab=INN[19:0] pinnumber=1}
N 980 640 1000 640 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 980 640 0 0 {name=g12 lab=INVRT pinnumber=1}
N 1580 770 1600 770 {lab=CO}
C {custom_devs/lab1_pin.sym} 1600 770 0 1 {name=g13 lab=CO pinnumber=1}
N 1580 790 1600 790 {lab=OUT[19:0]}
C {custom_devs/lab1_pin.sym} 1600 790 0 1 {name=g14 lab=OUT[19:0] pinnumber=1}
N 1440 790 1460 790 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 1440 790 0 0 {name=g15 lab=INVRT pinnumber=1}
N 1450 810 1460 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1450 810 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 580 720 600 720 {lab=CO}
C {custom_devs/lab1_pin.sym} 580 720 0 0 {name=g17 lab=CO pinnumber=1}
C {custom_devs/ipin.sym} 600 600 0 0 {name=g18 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 600 660 0 0 {name=g19 lab=IN[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 600 630 0 0 {name=g20 lab=INVRT pinnumber=0}
C {custom_devs/opin.sym} 600 690 0 0 {name=g21 lab=OUT[19:0] pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 940 730 0 0 {name=INV[19:0] spiceprefix=X}
C {km_lib/sym/KM_MXB4_3X1.sym} 1110 730 0 0 {name=MUX[19:0] spiceprefix=X}
C {diglib28/sym/INV20_1X1.sym} 1000 610 0 0 {name=BUF_0 spiceprefix=X}
C {km_lib/sym/KM_INC20.sym} 1460 740 0 0 {name=INC spiceprefix=X}
C {custom_devs/opin.sym} 600 720 0 0 {name=g22 lab=CO pinnumber=1}
N 930 780 930 820 {lab=VDD,VSS}
C {custom_devs/title.sym} 650 520 0 0 {name=l1 author="Kenneth Martin"}
