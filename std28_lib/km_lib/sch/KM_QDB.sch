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
N 190 370 210 370 {lab=QDB[23:0]}
N 210 310 230 310 {lab=INIT}
N 210 340 230 340 {lab=CLK[1:4]}
N 730 450 750 450 {lab=BTSB[3:0]}
N 730 430 750 430 {lab=RLA[23:4]}
N 730 490 750 490 {lab=CLK[1]}
N 730 510 750 510 {lab=VDD,VSS}
N 730 470 750 470 {lab=INIT}
N 890 450 910 450 {lab=VAL2_[23:0]}
N 210 250 230 250 {lab=QDA[23:0]}
N 480 210 500 210 {lab=QDA[23:0]}
N 910 250 930 250 {lab=CLK[2]}
N 920 270 930 270 {lab=VDD,VSS}
N 910 230 930 230 {lab=INIT}
N 480 250 500 250 {lab=CLK[2]}
N 490 270 500 270 {lab=VDD,VSS}
N 480 230 500 230 {lab=INIT}
N 640 210 930 210 {lab=MA[23:0]}
N 1920 210 1940 210 {lab=VAL1_[23:0]}
N 1760 250 1780 250 {lab=CLK[2]}
N 1770 270 1780 270 {lab=VDD,VSS}
N 1760 230 1780 230 {lab=INIT}
N 1340 250 1360 250 {lab=CLK[2]}
N 1350 270 1360 270 {lab=VDD,VSS}
N 1340 230 1360 230 {lab=INIT}
N 1070 210 1360 210 {lab=MB[23:0]}
N 1500 210 1780 210 {lab=MC[23:0]}
N 1430 650 1450 650 {lab=C2}
N 1100 630 1450 630 {lab=RL2_[23:0]}
N 1440 670 1450 670 {lab=VDD,VSS}
N 1920 640 1940 640 {lab=QDB[23:0]}
N 1770 700 1780 700 {lab=VDD,VSS}
N 1760 660 1780 660 {lab=INIT}
N 1100 610 1120 610 {lab=P2}
N 1100 650 1120 650 {lab=C2}
N 1100 590 1120 590 {lab=G2}
N 940 590 960 590 {lab=VSS}
N 940 610 960 610 {lab=VAL1_[23:0]}
N 950 670 960 670 {lab=VDD,VSS}
N 1760 680 1780 680 {lab=CLK[1]}
N 1490 640 1780 640 {lab=QDB_[23:0]}
N 940 630 960 630 {lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VAL2_[23:8]}
C {custom_devs/lab_pin2.sym} 230 190 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g2 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 280 0 1 {name=g3 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 370 0 0 {name=g4 lab=QDB[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 310 0 1 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 340 0 1 {name=g6 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 450 0 0 {name=g7 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 430 0 0 {name=g8 lab=RLA[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 490 0 0 {name=g9 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 510 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 470 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 450 0 1 {name=g12 lab=VAL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g13 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 210 0 0 {name=g14 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 250 0 0 {name=g15 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 920 270 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 230 0 0 {name=g17 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 250 0 0 {name=g18 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 490 270 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 230 0 0 {name=g20 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 785 210 0 0 {name=g21 lab=MA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1940 210 0 1 {name=g22 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 250 0 0 {name=g23 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1770 270 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 230 0 0 {name=g25 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 250 0 0 {name=g26 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1350 270 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 230 0 0 {name=g28 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 1215 210 0 0 {name=g29 lab=MB[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1645 210 0 0 {name=g30 lab=MC[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 650 0 0 {name=g31 lab=C2 pinnumber=1}
C {custom_devs/lab1_wire.sym} 1275 630 0 0 {name=g32 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1440 670 0 0 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1940 640 0 1 {name=g34 lab=QDB[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1770 700 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 660 0 0 {name=g36 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 610 0 1 {name=g37 lab=P2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 650 0 1 {name=g38 lab=C2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 590 0 1 {name=g39 lab=G2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 590 0 0 {name=g40 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 610 0 0 {name=g41 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 670 0 0 {name=g42 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 680 0 0 {name=g43 lab=CLK[1] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1640 640 0 0 {name=g44 lab=QDB_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 630 0 0 {name=g45 lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VAL2_[23:8] pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g46 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g47 lab=RLA[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g48 lab=BTSB[3:0] pinnumber=0}
C {custom_devs/opin.sym} 210 370 0 0 {name=g49 lab=QDB[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g50 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 210 340 0 0 {name=g51 lab=CLK[1:4] pinnumber=0}
C {km_lib/sym/KM_MULT2.sym} 750 400 0 0 {name=MLT2 spiceprefix=X}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g52 lab=QDA[23:0] pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 500 180 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 930 180 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1360 180 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1780 180 0 0 {name=REG4 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1780 610 0 0 {name=REG5 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 960 560 0 0 {name=CLA2 spiceprefix=X}
C {diglib28/sym/OR4_2X1.sym} 1450 610 0 0 {name=OR[23:0] spiceprefix=X}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
