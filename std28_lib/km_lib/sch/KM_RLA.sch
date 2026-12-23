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
N 280 390 300 390 {lab=VDD,VSS}
N 280 420 300 420 {lab=CS[19:0]}
N 280 480 300 480 {lab=BTSA[3:0]}
N 260 570 280 570 {lab=RLA[23:0]}
N 280 510 300 510 {lab=INIT}
N 280 540 300 540 {lab=CLK[1:4]}
N 1350 780 1370 780 {lab=RL2_[23:0]}
N 1510 780 1530 780 {lab=RLA[23:0]}
N 1350 820 1370 820 {lab=CLK[1]}
N 1360 840 1370 840 {lab=VDD,VSS}
N 1350 800 1370 800 {lab=INIT}
N 1520 430 1540 430 {lab=VAL1_[23:0]}
N 1360 470 1380 470 {lab=CLK[2]}
N 1370 490 1380 490 {lab=VDD,VSS}
N 1360 450 1380 450 {lab=INIT}
N 930 470 950 470 {lab=CLK[2]}
N 940 490 950 490 {lab=VDD,VSS}
N 930 450 950 450 {lab=INIT}
N 740 840 760 840 {lab=VDD,VDD,VDD,VDD,TRM2_[19:0]}
N 900 820 920 820 {lab=P2}
N 900 860 920 860 {lab=C2}
N 750 880 760 880 {lab=VDD,VSS}
N 1250 660 1260 660 {lab=VDD,VSS}
N 550 640 570 640 {lab=BTSA[3:0]}
N 550 620 570 620 {lab=SN[19:0]}
N 550 680 570 680 {lab=CLK[1]}
N 560 470 580 470 {lab=CLK[2]}
N 560 430 580 430 {lab=BTSA[3:0]}
N 560 490 580 490 {lab=VDD,VSS}
N 550 700 570 700 {lab=VDD,VSS}
N 560 450 580 450 {lab=INIT}
N 560 410 580 410 {lab=CS[19:0]}
N 550 660 570 660 {lab=INIT}
N 1320 640 1340 640 {lab=TRM2_[19:0]}
N 710 640 730 640 {lab=VAL2_[23:0]}
N 900 840 920 840 {lab=RL2_[23:0]}
N 1240 640 1260 640 {lab=VAL2_[23:4]}
N 720 430 950 430 {lab=MA[23:0]}
N 1090 430 1380 430 {lab=MB[23:0]}
N 900 800 920 800 {lab=G2}
N 740 800 760 800 {lab=VDD}
N 740 820 760 820 {lab=VAL1_[23:0]}
N 280 450 300 450 {lab=SN[19:0]}
C {custom_devs/lab_pin2.sym} 300 390 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 420 0 1 {name=g2 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 480 0 1 {name=g3 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 570 0 0 {name=g4 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 510 0 1 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 540 0 1 {name=g6 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 780 0 0 {name=g7 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1530 780 0 1 {name=g8 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 820 0 0 {name=g9 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1360 840 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 800 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1540 430 0 1 {name=g12 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 470 0 0 {name=g13 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1370 490 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 450 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 470 0 0 {name=g16 lab=CLK[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 490 0 0 {name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 450 0 0 {name=g18 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 740 840 0 0 {name=g19 lab=VDD,VDD,VDD,VDD,TRM2_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 820 0 1 {name=g20 lab=P2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 860 0 1 {name=g21 lab=C2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 880 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1250 660 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 640 0 0 {name=g24 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 620 0 0 {name=g25 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 680 0 0 {name=g26 lab=CLK[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 470 0 0 {name=g27 lab=CLK[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 430 0 0 {name=g28 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 560 490 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 700 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 450 0 0 {name=g31 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 410 0 0 {name=g32 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 660 0 0 {name=g33 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 640 0 1 {name=g34 lab=TRM2_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 640 0 1 {name=g35 lab=VAL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 840 0 1 {name=g36 lab=RL2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1240 640 0 0 {name=g37 lab=VAL2_[23:4] pinnumber=1}
C {custom_devs/lab1_wire.sym} 835 430 0 0 {name=g38 lab=MA[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1235 430 0 0 {name=g39 lab=MB[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 800 0 1 {name=g40 lab=G2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 740 800 0 0 {name=g41 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 820 0 0 {name=g42 lab=VAL1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 450 0 1 {name=g43 lab=SN[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 280 390 0 0 {name=g44 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 280 420 0 0 {name=g45 lab=CS[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 280 480 0 0 {name=g46 lab=BTSA[3:0] pinnumber=0}
C {custom_devs/opin.sym} 280 570 0 0 {name=g47 lab=RLA[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 280 510 0 0 {name=g48 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 280 540 0 0 {name=g49 lab=CLK[1:4] pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 1370 750 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 1380 400 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 950 400 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 760 770 0 0 {name=CLA2 spiceprefix=X}
C {km_lib/sym/KM_MULT2.sym} 570 590 0 0 {name=MLT2 spiceprefix=X}
C {km_lib/sym/KM_TERM1.sym} 580 380 0 0 {name=MLT1 spiceprefix=X}
C {custom_devs/ipin.sym} 280 450 0 0 {name=g50 lab=SN[19:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1260 610 0 0 {name=INV[19:0] spiceprefix=X}
C {custom_devs/title.sym} 320 310 0 0 {name=l1 author="Kenneth Martin"}
