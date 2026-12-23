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
N 210 190 230 190 {lab=VDD,VSS}
N 210 220 230 220 {lab=RLA[23:0]}
N 210 280 230 280 {lab=BTSB[3:0]}
N 190 370 210 370 {lab=RLB[23:0]}
N 210 310 230 310 {lab=INIT}
N 210 340 230 340 {lab=CLK[1:4]}
N 1560 610 1580 610 {lab=RL2_[23:0]}
N 1720 610 1740 610 {lab=RLB[23:0]}
N 1560 650 1580 650 {lab=CLK[1]}
N 1570 670 1580 670 {lab=VDD,VSS}
N 1560 630 1580 630 {lab=INIT}
N 950 670 970 670 {lab=VDD,VDD,VDD,VDD,VDD,VDD,VDD,VDD,TRM2_[15:0]}
N 1110 650 1130 650 {lab=P2}
N 1110 690 1130 690 {lab=C2}
N 960 710 970 710 {lab=VDD,VSS}
N 1460 490 1470 490 {lab=VDD,VSS}
N 760 470 780 470 {lab=BTSB[3:0]}
N 760 450 780 450 {lab=QDA[23:4]}
N 760 510 780 510 {lab=CLK[1]}
N 760 530 780 530 {lab=VDD,VSS}
N 760 490 780 490 {lab=INIT}
N 1530 470 1550 470 {lab=TRM2_[15:0]}
N 920 470 940 470 {lab=VAL2_[23:0]}
N 1110 670 1130 670 {lab=RL2_[23:0]}
N 1450 470 1470 470 {lab=VAL2_[23:8]}
N 1110 630 1130 630 {lab=G2}
N 950 630 970 630 {lab=VDD}
N 950 650 970 650 {lab=VAL1_[23:0]}
N 210 250 230 250 {lab=QDA[23:0]}
N 480 210 500 210 {lab=RLA[23:0]}
N 910 250 930 250 {lab=CLK[2]}
N 920 270 930 270 {lab=VDD,VSS}
N 910 230 930 230 {lab=INIT}
N 480 250 500 250 {lab=CLK[2]}
N 490 270 500 270 {lab=VDD,VSS}
N 480 230 500 230 {lab=INIT}
N 640 210 930 210 {lab=MA[23:0]}
N 1930 210 1950 210 {lab=VAL1_[23:0]}
N 1770 250 1790 250 {lab=CLK[2]}
N 1780 270 1790 270 {lab=VDD,VSS}
N 1770 230 1790 230 {lab=INIT}
N 1340 250 1360 250 {lab=CLK[2]}
N 1350 270 1360 270 {lab=VDD,VSS}
N 1340 230 1360 230 {lab=INIT}
N 1070 210 1360 210 {lab=MB[23:0]}
N 1500 210 1790 210 {lab=MC[23:0]}
C {custom_devs/lab_pin2.sym} 230 190 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g2 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 280 0 1 {name=g3 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 370 0 0 {name=g4 lab=RLB[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 310 0 1 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 340 0 1 {name=g6 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1560 610 0 0 {name=g7 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1740 610 0 1 {name=g8 lab=RLB[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1560 650 0 0 {name=g9 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1570 670 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1560 630 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 670 0 0 {name=g12 lab=VDD,VDD,VDD,VDD,VDD,VDD,VDD,VDD,TRM2_[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 650 0 1 {name=g13 lab=P2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 690 0 1 {name=g14 lab=C2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 710 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1460 490 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 470 0 0 {name=g17 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 450 0 0 {name=g18 lab=QDA[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 510 0 0 {name=g19 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 530 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 490 0 0 {name=g21 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1550 470 0 1 {name=g22 lab=TRM2_[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 470 0 1 {name=g23 lab=VAL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 670 0 1 {name=g24 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1450 470 0 0 {name=g25 lab=VAL2_[23:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 630 0 1 {name=g26 lab=G2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 630 0 0 {name=g27 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 650 0 0 {name=g28 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g29 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 210 0 0 {name=g30 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 250 0 0 {name=g31 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 920 270 0 0 {name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 230 0 0 {name=g33 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 250 0 0 {name=g34 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 490 270 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 230 0 0 {name=g36 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 785 210 0 0 {name=g37 lab=MA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1950 210 0 1 {name=g38 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1770 250 0 0 {name=g39 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1780 270 0 0 {name=g40 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1770 230 0 0 {name=g41 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 250 0 0 {name=g42 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1350 270 0 0 {name=g43 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 230 0 0 {name=g44 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 1215 210 0 0 {name=g45 lab=MB[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1645 210 0 0 {name=g46 lab=MC[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g47 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g48 lab=RLA[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g49 lab=BTSB[3:0] pinnumber=0}
C {custom_devs/opin.sym} 210 370 0 0 {name=g50 lab=RLB[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g51 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 210 340 0 0 {name=g52 lab=CLK[1:4] pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 1580 580 0 0 {name=REG5 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 970 600 0 0 {name=CLA2 spiceprefix=X}
C {km_lib/sym/KM_MULT2.sym} 780 420 0 0 {name=MLT2 spiceprefix=X}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g53 lab=QDA[23:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1470 440 0 0 {name=INV[15:0] spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1790 180 0 0 {name=REG4 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1360 180 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 930 180 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 500 180 0 0 {name=REG1 spiceprefix=X}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
