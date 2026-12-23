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
N 570 560 590 560 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 590 560 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 570 590 590 590 {lab=IN}
C {custom_devs/lab1_pin.sym} 590 590 0 1 {name=g2 lab=IN pinnumber=1}
N 550 620 570 620 {lab=OUT}
C {custom_devs/lab1_pin.sym} 550 620 0 0 {name=g3 lab=OUT pinnumber=1}
N 760 610 860 610 {lab=IN}
N 760 690 760 610 {lab=IN}
N 760 690 860 690 {lab=IN}
N 760 870 840 870 {lab=IN}
N 760 1010 840 1010 {lab=IN}
N 760 1010 760 870 {lab=IN}
N 760 870 760 690 {lab=IN}
N 740 690 760 690 {lab=IN}
C {custom_devs/lab1_pin.sym} 740 690 0 0 {name=g4 lab=IN pinnumber=1}
N 940 740 940 720 {lab=VSS}
C {custom_devs/lab_pin2.sym} 940 740 0 1 {name=g5 lab=VSS pinnumber=1}
N 940 580 940 560 {lab=VDD}
C {custom_devs/lab_pin2.sym} 940 560 0 1 {name=g6 lab=VDD pinnumber=1}
N 850 710 860 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 850 710 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 1260 810 1270 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1260 840 0 1 {name=g8 lab=VDD,VSS pinnumber=1}
N 920 1080 920 1040 {lab=VSS}
C {custom_devs/lab_pin2.sym} 920 1080 0 1 {name=g9 lab=VSS pinnumber=1}
N 920 840 920 820 {lab=VDD}
C {custom_devs/lab_pin2.sym} 920 820 0 1 {name=g10 lab=VDD pinnumber=1}
N 830 1030 840 1030 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 830 1030 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
N 1060 850 1070 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1060 850 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
N 1150 720 1150 700 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1150 700 0 1 {name=g13 lab=VDD pinnumber=1}
N 1150 880 1150 860 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1150 880 0 1 {name=g14 lab=VSS pinnumber=1}
N 1330 790 1350 790 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1350 790 0 1 {name=g15 lab=OUT pinnumber=1}
N 1040 750 1070 750 {lab=ND1}
N 980 650 1040 650 {lab=ND1}
N 1040 750 1040 650 {lab=ND1}
N 1040 830 1040 750 {lab=ND1}
N 1040 830 1070 830 {lab=ND1}
N 1040 940 1040 830 {lab=ND1}
N 980 940 1040 940 {lab=ND1}
C {custom_devs/lab_wire2.sym} 1005 650 0 0 {name=g16 lab=ND1 pinnumber=1}
N 800 910 840 910 {lab=ND2}
N 800 970 800 910 {lab=ND2}
N 1210 790 1270 790 {lab=ND2}
N 1190 790 1210 790 {lab=ND2}
N 1210 1130 1210 790 {lab=ND2}
N 800 1130 1210 1130 {lab=ND2}
N 800 1130 800 970 {lab=ND2}
N 800 970 840 970 {lab=ND2}
C {custom_devs/lab1_pin.sym} 800 940 0 1 {name=g17 lab=ND2 pinnumber=1}
C {devices/title.sym} 640 480 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 570 590 0 0 {name=g18 lab=IN pinnumber=0}
C {devices/ipin.sym} 570 560 0 0 {name=g19 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 570 620 0 0 {name=g20 lab=OUT pinnumber=1}
C {diglib28/sym/BUF4_1X1.sym} 1270 760 0 0 {name=BUF_1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2_12.sym} 840 840 0 0 {name=TARY1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 860 580 0 0 {name=TARY0 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1070 720 0 0 {name=TARY[2:3] spiceprefix=X}
N 1260 810 1260 840 {lab=VDD,VSS}
