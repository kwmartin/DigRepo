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
N 440 610 460 610 {lab=A[7:0]}
N 440 580 460 580 {lab=VDD,VSS}
N 420 670 440 670 {lab=S[7:0]}
N 420 700 440 700 {lab=CO}
N 660 660 670 660 {lab=VDD,VSS}
N 650 600 670 600 {lab=A[3:0]}
N 790 600 810 600 {lab=S[3:0]}
N 650 640 670 640 {lab=INC}
N 1150 600 1170 600 {lab=A[7:4]}
N 1290 600 1310 600 {lab=S[7:4]}
N 440 640 460 640 {lab=INC}
N 1290 640 1310 640 {lab=CO}
N 420 730 440 730 {lab=PN}
N 1290 620 1310 620 {lab=PN1}
N 1220 770 1230 770 {lab=VDD,VSS}
N 1290 740 1310 740 {lab=PN}
N 1130 730 1230 730 {lab=P0}
N 1060 750 1070 750 {lab=VDD,VSS}
N 1050 730 1070 730 {lab=PN0}
N 1050 820 1070 820 {lab=PN1}
N 1060 840 1070 840 {lab=VDD,VSS}
N 1140 750 1230 750 {lab=P1}
N 1130 820 1140 820 {lab=P1}
N 1140 750 1140 820 {lab=P1}
N 1160 660 1170 660 {lab=VDD,VSS}
N 1220 770 1220 800 {lab=VDD,VSS}
N 870 670 880 670 {lab=VDD,VSS}
N 860 650 880 650 {lab=PN0}
N 1020 630 1040 630 {lab=INC}
N 1030 670 1040 670 {lab=VDD,VSS}
N 1030 670 1030 680 {lab=VDD,VSS}
N 1090 640 1170 640 {lab=CI1}
N 790 640 810 640 {lab=CO0}
N 790 620 860 620 {lab=PN0}
N 860 620 860 650 {lab=PN0}
N 940 650 1040 650 {lab=INV_2}
C {custom_devs/lab1_pin.sym} 460 610 0 1 {name=g1 lab=A[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 460 580 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 420 670 0 0 {name=g3 lab=S[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 420 700 0 0 {name=g4 lab=CO pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 660 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 600 0 0 {name=g6 lab=A[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 600 0 1 {name=g7 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 640 0 0 {name=g8 lab=INC pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 600 0 0 {name=g9 lab=A[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 600 0 1 {name=g10 lab=S[7:4] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1135 640 0 0 {name=g11 lab=CI1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 640 0 1 {name=g12 lab=INC pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 640 0 1 {name=g13 lab=CO pinnumber=1}
C {custom_devs/lab1_pin.sym} 420 730 0 0 {name=g14 lab=PN pinnumber=1}
C {custom_devs/lab1_wire.sym} 860 620 0 1 {name=g15 lab=PN0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 620 0 1 {name=g16 lab=PN1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1220 800 0 1 {name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 740 0 1 {name=g18 lab=PN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1180 730 0 0 {name=g19 lab=P0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1060 750 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 730 0 0 {name=g21 lab=PN0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 820 0 0 {name=g22 lab=PN1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1060 840 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 785 0 1 {name=g24 lab=P1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 660 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/opin.sym} 440 670 0 0 {name=g26 lab=S[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 440 580 0 0 {name=g27 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 440 610 0 0 {name=g28 lab=A[7:0] pinnumber=0}
C {custom_devs/opin.sym} 440 700 0 0 {name=g29 lab=CO pinnumber=1}
C {custom_devs/ipin.sym} 440 640 0 0 {name=g30 lab=INC pinnumber=0}
C {custom_devs/opin.sym} 440 730 0 0 {name=g31 lab=PN pinnumber=1}
C {diglib28/sym/NAND2_2X1.sym} 1230 710 0 0 {name=NAND0 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1070 700 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1070 790 0 0 {name=INV1 spiceprefix=X}
C {km_lib/sym/KM_INC4.sym} 670 570 0 0 {name=INC_0 spiceprefix=X}
C {km_lib/sym/KM_INC4.sym} 1170 570 0 0 {name=INC_1 spiceprefix=X}
C {custom_devs/title.sym} 510 500 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 870 670 0 0 {name=g64 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 630 0 0 {name=g66 lab=INC pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 680 0 1 {name=g67 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 880 620 0 0 {name=INV2 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 1040 610 0 0 {name=AND1 spiceprefix=X}
C {custom_devs/lab1_pin.sym} 810 640 0 1 {name=g32 lab=CO0 pinnumber=1}
C {custom_devs/lab1_wire.sym} 1000 650 2 1 {name=g33 lab=INV_2 pinnumber=1}
