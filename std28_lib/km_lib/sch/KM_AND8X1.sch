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
N 570 520 590 520 {lab=A[7:0]}
N 570 490 590 490 {lab=VDD,VSS}
N 550 550 570 550 {lab=OUT}
N 1090 580 1100 580 {lab=VDD,VSS}
N 960 570 970 570 {lab=VDD,VSS}
N 960 780 970 780 {lab=VDD,VSS}
N 790 560 800 560 {lab=VDD,VSS}
N 790 670 800 670 {lab=VDD,VSS}
N 790 770 800 770 {lab=VDD,VSS}
N 790 880 800 880 {lab=VDD,VSS}
N 1200 570 1210 570 {lab=VDD,VSS}
N 1270 550 1290 550 {lab=OUT}
N 780 520 800 520 {lab=A[7]}
N 780 540 800 540 {lab=A[6]}
N 780 650 800 650 {lab=A[4]}
N 780 630 800 630 {lab=A[5]}
N 780 750 800 750 {lab=A[2]}
N 780 730 800 730 {lab=A[3]}
N 780 860 800 860 {lab=A[0]}
N 780 840 800 840 {lab=A[1]}
N 840 530 970 530 {lab=N445}
N 870 550 970 550 {lab=N447}
N 870 550 870 640 {lab=N447}
N 840 640 870 640 {lab=N447}
N 840 740 970 740 {lab=N451}
N 870 760 970 760 {lab=N453}
N 870 760 870 850 {lab=N453}
N 840 850 870 850 {lab=N453}
N 1030 540 1100 540 {lab=N455}
N 1060 560 1100 560 {lab=N458}
N 1060 560 1060 750 {lab=N458}
N 1030 750 1060 750 {lab=N458}
N 1140 550 1210 550 {lab=N460}
N 1090 580 1090 630 {lab=VDD,VSS}
N 960 570 960 620 {lab=VDD,VSS}
N 960 780 960 830 {lab=VDD,VSS}
N 1200 570 1200 620 {lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 590 520 0 1 {name=g1 lab=A[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 590 490 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 550 0 0 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 630 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 620 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 830 0 1 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 560 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 670 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 770 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 880 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1200 620 0 1 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1290 550 0 1 {name=g12 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 520 0 0 {name=g13 lab=A[7] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 540 0 0 {name=g14 lab=A[6] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 650 0 0 {name=g15 lab=A[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 630 0 0 {name=g16 lab=A[5] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 750 0 0 {name=g17 lab=A[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 730 0 0 {name=g18 lab=A[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 860 0 0 {name=g19 lab=A[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 840 0 0 {name=g20 lab=A[1] pinnumber=1}
C {custom_devs/lab1_wire.sym} 910 530 0 0 {name=g21 lab=N445 pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 585 0 1 {name=g22 lab=N447 pinnumber=1}
C {custom_devs/lab1_wire.sym} 910 740 0 0 {name=g23 lab=N451 pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 815 0 1 {name=g24 lab=N453 pinnumber=1}
C {custom_devs/lab1_wire.sym} 1080 540 0 0 {name=g25 lab=N455 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 665 0 1 {name=g26 lab=N458 pinnumber=1}
C {custom_devs/lab1_wire.sym} 1190 550 0 0 {name=g27 lab=N460 pinnumber=1}
C {custom_devs/ipin.sym} 570 490 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 570 520 0 0 {name=g29 lab=A[7:0] pinnumber=0}
C {custom_devs/opin.sym} 570 550 0 0 {name=g30 lab=OUT pinnumber=1}
C {diglib28/sym/NAND2_2X1.sym} 970 510 0 0 {name=NAND_0 spiceprefix=X}
C {diglib28/sym/NAND2_2X1.sym} 970 720 0 0 {name=NAND_1 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 1100 520 0 0 {name=NOR_2 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 800 500 0 0 {name=NOR_3 spiceprefix=X}
C {diglib28/sym/BUF8_1X1.sym} 1210 520 0 0 {name=BUF_4 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 800 610 0 0 {name=NOR_5 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 800 710 0 0 {name=NOR_6 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 800 820 0 0 {name=NOR_7 spiceprefix=X}
C {custom_devs/title.sym} 640 410 0 0 {name=l1 author="Kenneth Martin"}
