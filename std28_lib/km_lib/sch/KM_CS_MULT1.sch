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
N 220 340 240 340 {lab=D[15:0][23:0]}
N 220 280 240 280 {lab=SIG[19:0]}
N 1130 470 1140 470 {lab=VDD,VSS}
N 1120 410 1140 410 {lab=V[4][23:0]}
N 1120 430 1140 430 {lab=V[3][23:0]}
N 1120 450 1140 450 {lab=V[2][23:0]}
N 1300 430 1320 430 {lab=S0[24:0]}
N 1300 450 1320 450 {lab=C0[24:0]}
N 1290 570 1310 570 {lab=S1[24:0]}
N 1110 570 1130 570 {lab=C0[23:0]}
N 1110 550 1130 550 {lab=S0[23:0]}
N 1120 610 1130 610 {lab=VDD,VSS}
N 1110 590 1130 590 {lab=V[1][23:0]}
N 1290 590 1310 590 {lab=C1[24:0]}
N 1290 700 1310 700 {lab=S2[24:0]}
N 1110 700 1130 700 {lab=C1[23:0]}
N 1110 680 1130 680 {lab=S1[23:0]}
N 1120 740 1130 740 {lab=VDD,VSS}
N 1110 720 1130 720 {lab=V[0][23:0]}
N 1290 720 1310 720 {lab=C2[24:0]}
N 1100 820 1120 820 {lab=INV}
N 1110 900 1120 900 {lab=VDD,VSS}
N 1100 880 1120 880 {lab=Z[15:0],D[1][23:16]}
N 1100 840 1120 840 {lab=S2[23:0]}
N 1100 860 1120 860 {lab=C2[23:0]}
N 1280 880 1300 880 {lab=C3[24:0]}
N 1280 860 1300 860 {lab=S3[24:0]}
N 1280 1020 1300 1020 {lab=S[24:0]}
N 1280 1040 1300 1040 {lab=C[24:0]}
N 1110 1060 1120 1060 {lab=VDD,VSS}
N 1100 1020 1120 1020 {lab=C3[23:0]}
N 1100 1000 1120 1000 {lab=S3[23:0]}
N 1100 980 1120 980 {lab=INV}
N 590 310 610 310 {lab=D[15:0][23:0]}
N 750 290 770 290 {lab=V[4:0][23:0]}
N 600 330 610 330 {lab=VDD,VSS}
N 590 270 610 270 {lab=SIG[19:0]}
N 200 400 220 400 {lab=C[23:0]}
N 220 310 240 310 {lab=INV}
N 570 530 580 530 {lab=VDD,VSS}
N 640 510 660 510 {lab=Z[15:0]}
N 220 250 240 250 {lab=VDD,VSS}
N 200 370 220 370 {lab=S[23:0]}
C {custom_devs/lab1_pin.sym} 240 340 0 1 {name=g1 lab=D[15:0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 280 0 1 {name=g2 lab=SIG[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 470 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 410 0 0 {name=g4 lab=V[4][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 430 0 0 {name=g5 lab=V[3][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 450 0 0 {name=g6 lab=V[2][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 430 0 1 {name=g7 lab=S0[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 450 0 1 {name=g8 lab=C0[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 570 0 1 {name=g9 lab=S1[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 570 0 0 {name=g10 lab=C0[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 550 0 0 {name=g11 lab=S0[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1120 610 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 590 0 0 {name=g13 lab=V[1][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 590 0 1 {name=g14 lab=C1[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 700 0 1 {name=g15 lab=S2[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 700 0 0 {name=g16 lab=C1[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 680 0 0 {name=g17 lab=S1[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1120 740 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 720 0 0 {name=g19 lab=V[0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 720 0 1 {name=g20 lab=C2[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 820 0 0 {name=g21 lab=INV pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 900 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 880 0 0 {name=g23 lab=Z[15:0],D[1][23:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 840 0 0 {name=g24 lab=S2[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 860 0 0 {name=g25 lab=C2[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 880 0 1 {name=g26 lab=C3[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 860 0 1 {name=g27 lab=S3[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 1020 0 1 {name=g28 lab=S[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 1040 0 1 {name=g29 lab=C[24:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 1060 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 1020 0 0 {name=g31 lab=C3[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 1000 0 0 {name=g32 lab=S3[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 980 0 0 {name=g33 lab=INV pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 310 0 0 {name=g34 lab=D[15:0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 290 0 1 {name=g35 lab=V[4:0][23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 600 330 0 0 {name=g36 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 270 0 0 {name=g37 lab=SIG[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 400 0 0 {name=g38 lab=C[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 310 0 1 {name=g39 lab=INV pinnumber=1}
C {custom_devs/lab_pin2.sym} 570 530 0 0 {name=g40 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 510 0 1 {name=g41 lab=Z[15:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 250 0 1 {name=g42 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 370 0 0 {name=g43 lab=S[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 280 0 0 {name=g44 lab=SIG[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 220 340 0 0 {name=g45 lab=D[15:0][23:0] pinnumber=0}
C {km_lib/sym/CSA24_A3.sym} 1140 380 0 0 {name=CSADDR0 spiceprefix=X}
C {km_lib/sym/CSA24_A3.sym} 1130 520 0 0 {name=CSADDR1 spiceprefix=X}
C {km_lib/sym/CSA24_A2_NEGE.sym} 1120 790 0 0 {name=CSA4 spiceprefix=X}
C {km_lib/sym/CSA24_A3.sym} 1130 650 0 0 {name=CSADDR2 spiceprefix=X}
C {km_lib/sym/CSA24_A2P2E.sym} 1120 950 0 0 {name=CSA5 spiceprefix=X}
C {km_lib/sym/KM_COEFF_MUX1.sym} 610 240 0 0 {name=COEFFMUX spiceprefix=X}
C {custom_devs/opin.sym} 220 400 0 0 {name=g46 lab=C[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 310 0 0 {name=g47 lab=INV pinnumber=0}
C {diglib28/sym/TI_LO.sym} 580 480 0 0 {name=TILO[15:0] spiceprefix=X}
C {custom_devs/ipin.sym} 220 250 0 0 {name=g48 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 370 0 0 {name=g49 lab=S[23:0] pinnumber=1}
C {custom_devs/title.sym} 220 170 0 0 {name=l1 author="Kenneth Martin"}
