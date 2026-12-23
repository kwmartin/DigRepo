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
N 640 510 660 510 {lab=B[1:0]}
N 640 420 660 420 {lab=VDD,VSS}
N 640 450 660 450 {lab=CI}
N 640 480 660 480 {lab=A[1:0]}
N 630 570 640 570 {lab=P}
N 630 540 640 540 {lab=G}
N 630 630 640 630 {lab=CO}
N 630 600 640 600 {lab=S[1:0]}
N 1110 630 1130 630 {lab=P}
N 1040 640 1060 640 {lab=P1}
N 1040 620 1060 620 {lab=P0}
N 1050 660 1060 660 {lab=VDD,VSS}
N 860 540 870 540 {lab=VDD,VSS}
N 850 500 870 500 {lab=B[0]}
N 850 480 870 480 {lab=A[0]}
N 950 480 970 480 {lab=P0}
N 950 460 970 460 {lab=G0}
N 950 500 970 500 {lab=S[0]}
N 950 520 1240 520 {lab=C_0}
N 1320 500 1340 500 {lab=S[1]}
N 1320 480 1340 480 {lab=P1}
N 1230 540 1240 540 {lab=VDD,VSS}
N 1220 480 1240 480 {lab=A[1]}
N 1220 500 1240 500 {lab=B[1]}
N 1320 460 1340 460 {lab=G1}
N 1320 520 1340 520 {lab=C_1}
N 1260 950 1270 950 {lab=VDD,VSS}
N 1330 930 1350 930 {lab=CO}
N 1170 930 1270 930 {lab=CON}
N 950 780 970 780 {lab=P1}
N 950 760 970 760 {lab=G0}
N 1070 790 1170 790 {lab=N397}
N 1160 810 1170 810 {lab=VDD,VSS}
N 960 820 970 820 {lab=VDD,VSS}
N 950 800 970 800 {lab=G1}
N 1230 790 1250 790 {lab=G}
N 850 520 870 520 {lab=CI}
N 1060 1010 1070 1010 {lab=VDD,VSS}
N 1050 930 1070 930 {lab=G}
N 1050 950 1070 950 {lab=CI}
N 1050 970 1070 970 {lab=P0}
N 1050 990 1070 990 {lab=P1}
N 1260 950 1260 980 {lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 660 510 0 1 {name=g1 lab=B[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 420 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 450 0 1 {name=g3 lab=CI pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 480 0 1 {name=g4 lab=A[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 570 0 0 {name=g5 lab=P pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 540 0 0 {name=g6 lab=G pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 630 0 0 {name=g7 lab=CO pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 600 0 0 {name=g8 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 630 0 1 {name=g9 lab=P pinnumber=1}
C {custom_devs/lab1_pin.sym} 1040 640 0 0 {name=g10 lab=P1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1040 620 0 0 {name=g11 lab=P0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 660 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 860 540 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 500 0 0 {name=g14 lab=B[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 480 0 0 {name=g15 lab=A[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 480 0 1 {name=g16 lab=P0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 460 0 1 {name=g17 lab=G0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 500 0 1 {name=g18 lab=S[0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1095 520 0 0 {name=g19 lab=C_0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 500 0 1 {name=g20 lab=S[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 480 0 1 {name=g21 lab=P1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 540 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 480 0 0 {name=g23 lab=A[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 500 0 0 {name=g24 lab=B[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 460 0 1 {name=g25 lab=G1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 520 0 1 {name=g26 lab=C_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 980 0 1 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 930 0 1 {name=g28 lab=CO pinnumber=1}
C {custom_devs/lab1_wire.sym} 1220 930 0 0 {name=g29 lab=CON pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 780 0 0 {name=g30 lab=P1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 760 0 0 {name=g31 lab=G0 pinnumber=1}
C {custom_devs/lab1_wire.sym} 1120 790 0 0 {name=g32 lab=N397 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 810 0 0 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 820 0 0 {name=g34 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 800 0 0 {name=g35 lab=G1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 790 0 1 {name=g36 lab=G pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 520 0 0 {name=g37 lab=CI pinnumber=1}
C {custom_devs/lab_pin2.sym} 1060 1010 0 0 {name=g38 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 930 0 0 {name=g39 lab=G pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 950 0 0 {name=g40 lab=CI pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 970 0 0 {name=g41 lab=P0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 990 0 0 {name=g42 lab=P1 pinnumber=1}
C {custom_devs/title.sym} 710 340 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 640 420 0 0 {name=g43 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 640 480 0 0 {name=g44 lab=A[1:0] pinnumber=0}
C {custom_devs/ipin.sym} 640 510 0 0 {name=g45 lab=B[1:0] pinnumber=0}
C {custom_devs/ipin.sym} 640 450 0 0 {name=g46 lab=CI pinnumber=0}
C {custom_devs/opin.sym} 640 540 0 0 {name=g47 lab=G pinnumber=1}
C {custom_devs/opin.sym} 640 570 0 0 {name=g48 lab=P pinnumber=1}
C {custom_devs/opin.sym} 640 600 0 0 {name=g49 lab=S[1:0] pinnumber=1}
C {custom_devs/opin.sym} 640 630 0 0 {name=g50 lab=CO pinnumber=1}
C {diglib28/sym/AND2_2X1.sym} 1060 600 0 0 {name=AND1 spiceprefix=X}
C {km_lib/sym/CLA1.sym} 870 430 0 0 {name=CLA1_0 spiceprefix=X}
C {km_lib/sym/CLA1.sym} 1240 430 0 0 {name=CLA1_1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1270 900 0 0 {name=INV3 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1170 760 0 0 {name=INV1 spiceprefix=X}
C {km_lib/sym/KM_NAB_C2_3X1.sym} 970 730 0 0 {name=NAB_C1 spiceprefix=X}
C {km_lib/sym/KM_NA_BCD.sym} 1070 900 0 0 {name=GT_1 spiceprefix=X}
