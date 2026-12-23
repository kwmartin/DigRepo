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
N 160 390 180 390 {lab=VDD,VSS}
N 160 420 180 420 {lab=CS[19:0]}
N 160 480 180 480 {lab=BTSA[3:0]}
N 140 570 160 570 {lab=QDA[23:0]}
N 160 510 180 510 {lab=INIT}
N 160 540 180 540 {lab=CLK[1:4]}
N 1160 830 1460 830 {lab=QDA_[23:0]}
N 1600 830 1620 830 {lab=QDA[23:0]}
N 1440 870 1460 870 {lab=CLK[1]}
N 1450 890 1460 890 {lab=VDD,VSS}
N 1440 850 1460 850 {lab=INIT}
N 1520 430 1540 430 {lab=VAL1_[23:0]}
N 1360 470 1380 470 {lab=CLK[2]}
N 1370 490 1380 490 {lab=VDD,VSS}
N 1360 450 1380 450 {lab=INIT}
N 930 470 950 470 {lab=CLK[2]}
N 940 490 950 490 {lab=VDD,VSS}
N 930 450 950 450 {lab=INIT}
N 610 820 630 820 {lab=VSS,VSS,VSS,VSS,VAL2_[23:4]}
N 770 800 790 800 {lab=P2}
N 770 840 790 840 {lab=C2}
N 620 860 630 860 {lab=VDD,VSS}
N 550 640 570 640 {lab=BTSA[3:0]}
N 550 620 570 620 {lab=CS[19:0]}
N 550 680 570 680 {lab=CLK[1]}
N 560 470 580 470 {lab=CLK[2]}
N 560 430 580 430 {lab=BTSA[3:0]}
N 560 490 580 490 {lab=VDD,VSS}
N 550 700 570 700 {lab=VDD,VSS}
N 560 450 580 450 {lab=INIT}
N 560 410 580 410 {lab=SN[19:0]}
N 550 660 570 660 {lab=INIT}
N 710 640 730 640 {lab=VAL2_[23:0]}
N 770 820 1120 820 {lab=RL2_[23:0]}
N 720 430 950 430 {lab=MA[23:0]}
N 1090 430 1380 430 {lab=MB[23:0]}
N 770 780 790 780 {lab=G2}
N 610 780 630 780 {lab=VSS}
N 610 800 630 800 {lab=VAL1_[23:0]}
N 160 450 180 450 {lab=SN[19:0]}
N 1110 860 1120 860 {lab=VDD,VSS}
N 1100 840 1120 840 {lab=C2}
C {custom_devs/lab_pin2.sym} 180 390 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 420 0 1 {name=g2 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 480 0 1 {name=g3 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 570 0 0 {name=g4 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 510 0 1 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 540 0 1 {name=g6 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1310 830 0 0 {name=g7 lab=QDA_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1620 830 0 1 {name=g8 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1440 870 0 0 {name=g9 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1450 890 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1440 850 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1540 430 0 1 {name=g12 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 470 0 0 {name=g13 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1370 490 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 450 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 470 0 0 {name=g16 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 490 0 0 {name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 450 0 0 {name=g18 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 610 820 0 0 {name=g19 lab=VSS,VSS,VSS,VSS,VAL2_[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 800 0 1 {name=g20 lab=P2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 840 0 1 {name=g21 lab=C2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 860 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 640 0 0 {name=g23 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 620 0 0 {name=g24 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 680 0 0 {name=g25 lab=CLK[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 470 0 0 {name=g26 lab=CLK[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 430 0 0 {name=g27 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 560 490 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 700 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 450 0 0 {name=g30 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 410 0 0 {name=g31 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 660 0 0 {name=g32 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 640 0 1 {name=g33 lab=VAL2_[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 945 820 0 0 {name=g34 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 835 430 0 0 {name=g35 lab=MA[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1235 430 0 0 {name=g36 lab=MB[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 780 0 1 {name=g37 lab=G2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 610 780 0 0 {name=g38 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 800 0 0 {name=g39 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 450 0 1 {name=g40 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 860 0 0 {name=g41 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 840 0 0 {name=g42 lab=C2 pinnumber=1}
C {custom_devs/ipin.sym} 160 390 0 0 {name=g43 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 160 420 0 0 {name=g44 lab=CS[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 480 0 0 {name=g45 lab=BTSA[3:0] pinnumber=0}
C {custom_devs/opin.sym} 160 570 0 0 {name=g46 lab=QDA[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 510 0 0 {name=g47 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 160 540 0 0 {name=g48 lab=CLK[1:4] pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 1460 800 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1380 400 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 950 400 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 630 750 0 0 {name=CLA2 spiceprefix=X}
C {km_lib/sym/KM_MULT2.sym} 570 590 0 0 {name=MLT2 spiceprefix=X}
C {km_lib/sym/KM_TERM1.sym} 580 380 0 0 {name=MLT1 spiceprefix=X}
C {custom_devs/ipin.sym} 160 450 0 0 {name=g49 lab=SN[19:0] pinnumber=0}
C {diglib28/sym/OR4_2X1.sym} 1120 800 0 0 {name=OR[23:0] spiceprefix=X}
C {custom_devs/title.sym} 200 310 0 0 {name=l1 author="Kenneth Martin"}
