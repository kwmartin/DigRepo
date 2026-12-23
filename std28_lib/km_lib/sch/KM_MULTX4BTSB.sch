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
N 130 110 150 110 {lab=VDD,VSS}
N 130 140 150 140 {lab=IN[23:0]}
N 130 170 150 170 {lab=K[3:0]}
N 110 260 130 260 {lab=OUT[23:0]}
N 1020 420 1030 420 {lab=VDD,VSS}
N 1010 340 1030 340 {lab=VSS}
N 1170 380 1450 380 {lab=S0_[23:0]}
N 1170 360 1190 360 {lab=P0}
N 1170 400 1190 400 {lab=C0}
N 1170 340 1190 340 {lab=G0}
N 1590 380 1610 380 {lab=RG0_[23:0]}
N 1440 440 1450 440 {lab=VDD,VSS}
N 1430 400 1450 400 {lab=INIT}
N 550 400 560 400 {lab=VDD,VSS}
N 540 360 560 360 {lab=VSS,VSS,VSS,VSS,IN[23:4]}
N 540 380 560 380 {lab=K[0]}
N 700 360 1030 360 {lab=N0_[23:0]}
N 540 470 560 470 {lab=K[1]}
N 540 450 560 450 {lab=VSS,VSS,VSS,IN[23:3]}
N 550 490 560 490 {lab=VDD,VSS}
N 980 380 1030 380 {lab=N1_[23:0]}
N 980 380 980 450 {lab=N1_[23:0]}
N 700 450 980 450 {lab=N1_[23:0]}
N 540 650 560 650 {lab=K[3]}
N 540 630 560 630 {lab=VSS,IN[23:1]}
N 550 670 560 670 {lab=VDD,VSS}
N 540 560 560 560 {lab=K[2]}
N 540 540 560 540 {lab=VSS,VSS,IN[23:2]}
N 550 580 560 580 {lab=VDD,VSS}
N 1170 540 1190 540 {lab=P1}
N 1170 520 1190 520 {lab=G1}
N 1170 580 1190 580 {lab=C1}
N 1020 600 1030 600 {lab=VDD,VSS}
N 1010 520 1030 520 {lab=VSS}
N 700 540 1030 540 {lab=N2_[23:0]}
N 980 560 1030 560 {lab=N3_[23:0]}
N 700 630 980 630 {lab=N3_[23:0]}
N 980 560 980 630 {lab=N3_[23:0]}
N 1590 560 1610 560 {lab=RG1_[23:0]}
N 1440 620 1450 620 {lab=VDD,VSS}
N 1430 580 1450 580 {lab=INIT}
N 1170 560 1450 560 {lab=S1_[23:0]}
N 1430 600 1450 600 {lab=CLK2}
N 720 770 740 770 {lab=P2}
N 720 750 740 750 {lab=G2}
N 720 810 740 810 {lab=C2}
N 570 830 580 830 {lab=VDD,VSS}
N 560 750 580 750 {lab=VSS}
N 560 770 580 770 {lab=RG0_[23:0]}
N 560 790 580 790 {lab=RG1_[23:0]}
N 720 790 740 790 {lab=S2_[23:0]}
N 130 200 150 200 {lab=INIT}
N 130 230 150 230 {lab=CLK}
N 1430 420 1450 420 {lab=CLK2}
N 1310 810 1330 810 {lab=CLK1}
N 1470 770 1490 770 {lab=OUT[23:0]}
N 1320 830 1330 830 {lab=VDD,VSS}
N 1310 790 1330 790 {lab=INIT}
N 1310 770 1330 770 {lab=VSS,VSS,VSS,S2_[23:3]}
N 1180 170 1190 170 {lab=VDD,VSS}
N 1040 170 1050 170 {lab=VDD,VSS}
N 1030 150 1050 150 {lab=CLK}
N 1110 150 1190 150 {lab=CLK1}
N 1250 150 1270 150 {lab=CLK2}
N 1180 170 1180 200 {lab=VDD,VSS}
N 1020 420 1020 440 {lab=VDD,VSS}
N 1020 600 1020 620 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 150 110 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 140 0 1 {name=g2 lab=IN[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 170 0 1 {name=g3 lab=K[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 110 260 0 0 {name=g4 lab=OUT[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1020 440 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 340 0 0 {name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 1315 380 0 0 {name=g7 lab=S0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 360 0 1 {name=g8 lab=P0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 400 0 1 {name=g9 lab=C0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 340 0 1 {name=g10 lab=G0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 380 0 1 {name=g11 lab=RG0_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1440 440 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 400 0 0 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 400 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 360 0 0 {name=g15 lab=VSS,VSS,VSS,VSS,IN[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 380 0 0 {name=g16 lab=K[0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 890 360 0 0 {name=g17 lab=N0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 470 0 0 {name=g18 lab=K[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 450 0 0 {name=g19 lab=VSS,VSS,VSS,IN[23:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 490 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 985 380 0 0 {name=g21 lab=N1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 650 0 0 {name=g22 lab=K[3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 630 0 0 {name=g23 lab=VSS,IN[23:1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 670 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 560 0 0 {name=g25 lab=K[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 540 0 0 {name=g26 lab=VSS,VSS,IN[23:2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 580 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_wire3.sym} 1190 540 0 0 {name=g28 lab=P1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 520 0 1 {name=g29 lab=G1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 580 0 1 {name=g30 lab=C1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1020 620 0 1 {name=g31 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 520 0 0 {name=g32 lab=VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 890 540 0 0 {name=g33 lab=N2_[23:0] pinnumber=1}
C {custom_devs/lab_wire2.sym} 985 560 0 0 {name=g34 lab=N3_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 560 0 1 {name=g35 lab=RG1_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1440 620 0 0 {name=g36 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 580 0 0 {name=g37 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 1310 560 0 0 {name=g38 lab=S1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 600 0 0 {name=g39 lab=CLK2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 770 0 1 {name=g40 lab=P2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 750 0 1 {name=g41 lab=G2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 810 0 1 {name=g42 lab=C2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 570 830 0 0 {name=g43 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 560 750 0 0 {name=g44 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 770 0 0 {name=g45 lab=RG0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 790 0 0 {name=g46 lab=RG1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 790 0 1 {name=g47 lab=S2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 200 0 1 {name=g48 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 230 0 1 {name=g49 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 420 0 0 {name=g50 lab=CLK2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 810 0 0 {name=g51 lab=CLK1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1490 770 0 1 {name=g52 lab=OUT[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1320 830 0 0 {name=g53 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 790 0 0 {name=g54 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1310 770 0 0 {name=g55 lab=VSS,VSS,VSS,S2_[23:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 200 0 1 {name=g56 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1040 170 0 0 {name=g57 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 150 0 0 {name=g58 lab=CLK pinnumber=1}
C {custom_devs/lab1_wire.sym} 1160 150 0 0 {name=g59 lab=CLK1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 150 0 1 {name=g60 lab=CLK2 pinnumber=1}
C {custom_devs/ipin.sym} 130 110 0 0 {name=g61 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 130 140 0 0 {name=g62 lab=IN[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 130 170 0 0 {name=g63 lab=K[3:0] pinnumber=0}
C {custom_devs/opin.sym} 130 260 0 0 {name=g64 lab=OUT[23:0] pinnumber=1}
C {km_lib/sym/KM_INGAT.sym} 560 330 0 0 {name=GT0 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 1030 310 0 0 {name=CLA0 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1450 350 0 0 {name=REG0 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 560 420 0 0 {name=GT1 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 560 600 0 0 {name=GT3 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 1030 490 0 0 {name=CLA1 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 560 510 0 0 {name=GT2 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1450 530 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 580 720 0 0 {name=CLA2 spiceprefix=X}
C {custom_devs/ipin.sym} 130 200 0 0 {name=g65 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 130 230 0 0 {name=g66 lab=CLK pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 1330 740 0 0 {name=REG2 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 1190 120 0 0 {name=BUF[0:1] spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 1050 120 0 0 {name=BUF[2:3] spiceprefix=X}
C {custom_devs/title.sym} 170 30 0 0 {name=l1 author="Kenneth Martin"}
