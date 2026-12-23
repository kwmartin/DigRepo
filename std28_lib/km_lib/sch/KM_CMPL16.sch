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
N 690 610 710 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 710 610 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 690 640 710 640 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 710 640 0 1 {name=g2 lab=INVRT pinnumber=1}
N 690 670 710 670 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 710 670 0 1 {name=g3 lab=IN[15:0] pinnumber=1}
N 680 700 690 700 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 680 700 0 0 {name=g4 lab=OUT[15:0] pinnumber=1}
N 1080 650 1180 650 {lab=INVRTN}
N 1180 730 1180 650 {lab=INVRTN}
C {custom_devs/lab1_pin.sym} 1180 690 0 1 {name=g5 lab=INVRTN pinnumber=1}
N 1220 770 1240 770 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1240 770 0 1 {name=g6 lab=OUT[15:0] pinnumber=1}
N 1150 800 1160 800 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1150 800 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 940 760 960 760 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 940 760 0 0 {name=g8 lab=IN[15:0] pinnumber=1}
N 950 780 960 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 950 780 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 1010 670 1020 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1010 670 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1020 760 1160 760 {lab=INN[15:0]}
C {custom_devs/lab1_wire.sym} 1150 760 0 0 {name=g11 lab=INN[15:0] pinnumber=1}
N 1000 650 1020 650 {lab=INVRT}
C {custom_devs/lab1_pin.sym} 1000 650 0 0 {name=g12 lab=INVRT pinnumber=1}
N 1140 780 1160 780 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 1140 780 0 0 {name=g13 lab=IN[15:0] pinnumber=1}
C {custom_devs/title.sym} 740 530 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 690 610 0 0 {name=g14 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 690 670 0 0 {name=g15 lab=IN[15:0] pinnumber=0}
C {custom_devs/ipin.sym} 690 640 0 0 {name=g16 lab=INVRT pinnumber=0}
C {custom_devs/opin.sym} 690 700 0 0 {name=g17 lab=OUT[15:0] pinnumber=1}
C {diglib28/sym/INV16_1X1.sym} 1020 620 0 0 {name=BUF_1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 960 730 0 0 {name=INV[15:0] spiceprefix=X}
C {km_lib/sym/KM_MXB4_3X1.sym} 1160 730 0 0 {name=MUX[15:0] spiceprefix=X}
