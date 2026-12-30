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
N 340 380 360 380 {lab=VDD,VSS}
N 340 410 360 410 {lab=CS[19:0]}
N 340 470 360 470 {lab=BTSA[3:0]}
N 320 590 340 590 {lab=RL[23:0]}
N 340 530 360 530 {lab=INIT}
N 340 560 360 560 {lab=CLK[1:4]}
N 340 440 360 440 {lab=SN[19:0]}
N 1160 400 1180 400 {lab=BTSB_DLY[3:0]}
N 1000 400 1020 400 {lab=BTSB[3:0]}
N 1010 460 1020 460 {lab=VDD,VSS}
N 1000 440 1020 440 {lab=CLK[1]}
N 1000 420 1020 420 {lab=INIT}
N 1340 810 1360 810 {lab=RLA[23:0]}
N 1340 850 1360 850 {lab=BTSB_DLY[3:0]}
N 1340 830 1360 830 {lab=QDA[23:0]}
N 1340 870 1360 870 {lab=INIT}
N 1340 890 1360 890 {lab=CLK[1:4]}
N 1340 910 1360 910 {lab=VDD,VSS}
N 1350 630 1370 630 {lab=RLA[23:0]}
N 1350 670 1370 670 {lab=BTSB_DLY[3:0]}
N 1350 690 1370 690 {lab=INIT}
N 1350 710 1370 710 {lab=CLK[1:4]}
N 1350 730 1370 730 {lab=VDD,VSS}
N 1350 650 1370 650 {lab=QDA[23:0]}
N 790 830 810 830 {lab=QDA[23:0]}
N 610 810 630 810 {lab=CS[19:0]}
N 610 850 630 850 {lab=BTSA[3:0]}
N 610 870 630 870 {lab=INIT}
N 610 890 630 890 {lab=CLK[1:4]}
N 610 910 630 910 {lab=VDD,VSS}
N 610 830 630 830 {lab=SN[19:0]}
N 610 630 630 630 {lab=CS[19:0]}
N 610 670 630 670 {lab=BTSA[3:0]}
N 610 690 630 690 {lab=INIT}
N 610 710 630 710 {lab=CLK[1:4]}
N 790 650 810 650 {lab=RLA[23:0]}
N 610 730 630 730 {lab=VDD,VSS}
N 610 650 630 650 {lab=SN[19:0]}
N 1530 650 1550 650 {lab=RL[23:0]}
N 1520 830 1540 830 {lab=QD[23:0]}
N 340 500 360 500 {lab=BTSB[3:0]}
N 320 620 340 620 {lab=QD[23:0]}
C {custom_devs/lab_pin2.sym} 360 380 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 410 0 1 {name=g2 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 470 0 1 {name=g3 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 320 590 0 0 {name=g4 lab=RL[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 530 0 1 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 560 0 1 {name=g6 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 440 0 1 {name=g7 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 400 0 1 {name=g8 lab=BTSB_DLY[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 400 0 0 {name=g9 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 460 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 440 0 0 {name=g11 lab=CLK[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 420 0 0 {name=g12 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 810 0 0 {name=g13 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 850 0 0 {name=g14 lab=BTSB_DLY[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 830 0 0 {name=g15 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 870 0 0 {name=g16 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 890 0 0 {name=g17 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1340 910 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 630 0 0 {name=g19 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 670 0 0 {name=g20 lab=BTSB_DLY[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 690 0 0 {name=g21 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 710 0 0 {name=g22 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1350 730 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 650 0 0 {name=g24 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 830 0 1 {name=g25 lab=QDA[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 810 0 0 {name=g26 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 850 0 0 {name=g27 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 870 0 0 {name=g28 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 890 0 0 {name=g29 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 610 910 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 830 0 0 {name=g31 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 630 0 0 {name=g32 lab=CS[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 670 0 0 {name=g33 lab=BTSA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 690 0 0 {name=g34 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 710 0 0 {name=g35 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 650 0 1 {name=g36 lab=RLA[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 610 730 0 0 {name=g37 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 650 0 0 {name=g38 lab=SN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1550 650 0 1 {name=g39 lab=RL[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1540 830 0 1 {name=g40 lab=QD[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 500 0 1 {name=g41 lab=BTSB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 320 620 0 0 {name=g42 lab=QD[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 340 380 0 0 {name=g43 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 340 410 0 0 {name=g44 lab=CS[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 340 470 0 0 {name=g45 lab=BTSA[3:0] pinnumber=0}
C {custom_devs/opin.sym} 340 590 0 0 {name=g46 lab=RL[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 340 530 0 0 {name=g47 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 340 560 0 0 {name=g48 lab=CLK[1:4] pinnumber=0}
C {custom_devs/ipin.sym} 340 440 0 0 {name=g49 lab=SN[19:0] pinnumber=0}
C {km_lib/sym/KM_DLYRG4.sym} 1020 370 0 0 {name=DLY_BTSB spiceprefix=X}
C {km_lib/sym/KM_QDB.sym} 1360 780 0 0 {name=QDB spiceprefix=X}
C {km_lib/sym/KM_QDA.sym} 630 780 0 0 {name=XQDA spiceprefix=X}
C {km_lib/sym/KM_RLB.sym} 1370 600 0 0 {name=RLB spiceprefix=X}
C {km_lib/sym/KM_RLA.sym} 630 600 0 0 {name=XRLA spiceprefix=X}
C {custom_devs/ipin.sym} 340 500 0 0 {name=g50 lab=BTSB[3:0] pinnumber=0}
C {custom_devs/opin.sym} 340 620 0 0 {name=g51 lab=QD[23:0] pinnumber=1}
C {custom_devs/title.sym} 390 300 0 0 {name=l1 author="Kenneth Martin"}
