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
N 430 180 450 180 {lab=VDD,VSS}
N 410 360 430 360 {lab=DAT[5:0]}
N 430 210 450 210 {lab=K[3:0]}
N 430 240 450 240 {lab=IN_0_[5:0]}
N 740 380 760 380 {lab=ADDR_[3:0]}
N 750 420 760 420 {lab=VDD,VSS}
N 740 400 760 400 {lab=IN_[3:0]_0}
N 940 380 960 380 {lab=DATA_0_}
N 940 490 960 490 {lab=DATA_[1]}
N 740 510 760 510 {lab=IN_[3:0]_1}
N 750 530 760 530 {lab=VDD,VSS}
N 740 490 760 490 {lab=ADDR_[3:0]}
N 940 600 960 600 {lab=DATA_[2]}
N 740 620 760 620 {lab=IN_[3:0]_2}
N 750 640 760 640 {lab=VDD,VSS}
N 740 600 760 600 {lab=ADDR_[3:0]}
N 940 710 960 710 {lab=DATA_[3]}
N 740 730 760 730 {lab=IN_[3:0]_3}
N 750 750 760 750 {lab=VDD,VSS}
N 740 710 760 710 {lab=ADDR_[3:0]}
N 940 930 960 930 {lab=DATA_[5]}
N 740 950 760 950 {lab=IN_[3:0]_5}
N 750 970 760 970 {lab=VDD,VSS}
N 740 930 760 930 {lab=ADDR_[3:0]}
N 940 820 960 820 {lab=DATA_[4]}
N 740 840 760 840 {lab=IN_[3:0]_4}
N 750 860 760 860 {lab=VDD,VSS}
N 740 820 760 820 {lab=ADDR_[3:0]}
N 880 220 900 220 {lab=K[3:0]}
N 890 240 900 240 {lab=VDD,VSS}
N 430 270 450 270 {lab=IN_1_[5:0]}
N 430 300 450 300 {lab=IN_2_[5:0]}
N 430 330 450 330 {lab=IN_3_[5:0]}
N 690 1120 700 1120 {lab=VDD,VSS}
N 680 1060 700 1060 {lab=K[3]}
N 680 1080 700 1080 {lab=K[2]}
N 680 1100 700 1100 {lab=K[1]}
N 840 1120 850 1120 {lab=VDD,VSS}
N 690 1250 700 1250 {lab=VDD,VSS}
N 680 1190 700 1190 {lab=K[2]}
N 680 1210 700 1210 {lab=K[1]}
N 680 1230 700 1230 {lab=K[0]}
N 800 1100 850 1100 {lab=N6111}
N 760 1210 800 1210 {lab=N6111}
N 800 1100 800 1210 {lab=N6111}
N 760 1080 850 1080 {lab=N6113}
N 910 1090 930 1090 {lab=DAT[0]}
N 1440 1100 1450 1100 {lab=VDD,VSS}
N 1140 1120 1150 1120 {lab=VDD,VSS}
N 1130 1100 1150 1100 {lab=K[1]}
N 1130 1080 1150 1080 {lab=K[2]}
N 1130 1060 1150 1060 {lab=K[3]}
N 1430 1060 1450 1060 {lab=DATA_[1:5]}
N 1200 1080 1450 1080 {lab=OR1}
N 1500 1070 1520 1070 {lab=DAT[1:5]}
N 1020 220 1340 220 {lab=SLCT[3:0]}
N 1400 220 1420 220 {lab=ADDR_[3:0]}
N 1330 240 1340 240 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 450 180 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 360 0 0 {name=g2 lab=DAT[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 210 0 1 {name=g3 lab=K[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 240 0 1 {name=g4 lab=IN_0_[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 380 0 0 {name=g5 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 420 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 400 0 0 {name=g7 lab=IN_[3:0]_0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 380 0 1 {name=g8 lab=DATA_0_ pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 490 0 1 {name=g9 lab=DATA_[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 510 0 0 {name=g10 lab=IN_[3:0]_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 530 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 490 0 0 {name=g12 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 600 0 1 {name=g13 lab=DATA_[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 620 0 0 {name=g14 lab=IN_[3:0]_2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 640 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 600 0 0 {name=g16 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 710 0 1 {name=g17 lab=DATA_[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 730 0 0 {name=g18 lab=IN_[3:0]_3 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 750 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 710 0 0 {name=g20 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 930 0 1 {name=g21 lab=DATA_[5] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 950 0 0 {name=g22 lab=IN_[3:0]_5 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 970 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 930 0 0 {name=g24 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 820 0 1 {name=g25 lab=DATA_[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 840 0 0 {name=g26 lab=IN_[3:0]_4 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 860 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 820 0 0 {name=g28 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 220 0 0 {name=g29 lab=K[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 240 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 270 0 1 {name=g31 lab=IN_1_[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 300 0 1 {name=g32 lab=IN_2_[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 330 0 1 {name=g33 lab=IN_3_[5:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 1120 0 0 {name=g34 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1060 0 0 {name=g35 lab=K[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1080 0 0 {name=g36 lab=K[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1100 0 0 {name=g37 lab=K[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 840 1120 0 0 {name=g38 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 1250 0 0 {name=g39 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1190 0 0 {name=g40 lab=K[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1210 0 0 {name=g41 lab=K[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 1230 0 0 {name=g42 lab=K[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 1155 0 1 {name=g43 lab=N6111 pinnumber=1}
C {custom_devs/lab1_wire.sym} 820 1080 0 0 {name=g44 lab=N6113 pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 1090 0 1 {name=g45 lab=DAT[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1440 1100 0 0 {name=g46 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 1120 0 0 {name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 1100 0 0 {name=g48 lab=K[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 1080 0 0 {name=g49 lab=K[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 1060 0 0 {name=g50 lab=K[3] pinnumber=1}
C {custom_devs/lab_wire2.sym} 1430 1060 0 0 {name=g51 lab=DATA_[1:5] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1325 1080 0 0 {name=g52 lab=OR1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 1070 0 1 {name=g53 lab=DAT[1:5] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1180 220 0 0 {name=g54 lab=SLCT[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1420 220 0 1 {name=g55 lab=ADDR_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1330 240 0 0 {name=g56 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 470 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 430 360 0 0 {name=g57 lab=DAT[5:0] pinnumber=1}
C {custom_devs/ipin.sym} 430 180 0 0 {name=g58 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 430 210 0 0 {name=g59 lab=K[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 430 240 0 0 {name=g60 lab=IN_0_[5:0] pinnumber=0}
C {km_lib/sym/KM_MX_4X1.sym} 760 350 0 0 {name=MUX_0 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 460 0 0 {name=MUX_1 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 570 0 0 {name=MUX_2 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 680 0 0 {name=MUX_3 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 900 0 0 {name=MUX_5 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 790 0 0 {name=MUX_4 spiceprefix=X}
C {km_lib/sym/KM_MLT_DCDR2.sym} 900 190 0 0 {name=DECA spiceprefix=X}
C {diglib28/sym/BUF40_1X1.sym} 1340 190 0 0 {name=BUF[3:0] spiceprefix=X}
C {custom_devs/ipin.sym} 430 270 0 0 {name=g61 lab=IN_1_[5:0] pinnumber=0}
C {custom_devs/ipin.sym} 430 300 0 0 {name=g62 lab=IN_2_[5:0] pinnumber=0}
C {custom_devs/ipin.sym} 430 330 0 0 {name=g63 lab=IN_3_[5:0] pinnumber=0}
C {diglib28/sym/NAND2_2X1.sym} 850 1060 0 0 {name=NAND_6 spiceprefix=X}
C {diglib28/sym/NAND2_3X1.sym} 700 1040 0 0 {name=NAND_7 spiceprefix=X}
C {diglib28/sym/NAND2_3X1.sym} 700 1170 0 0 {name=NAND_8 spiceprefix=X}
C {diglib28/sym/OR2_3X1.sym} 1150 1040 0 0 {name=OR_9 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 1450 1040 0 0 {name=NAND[1:5] spiceprefix=X}
