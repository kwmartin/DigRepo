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
N 1150 800 1170 800 {lab=ON}
N 780 760 830 760 {lab=ON}
N 830 760 860 760 {lab=ON}
N 830 760 830 740 {lab=ON}
N 830 930 830 760 {lab=ON}
N 1150 930 1150 800 {lab=ON}
N 1150 800 1150 720 {lab=ON}
N 1150 720 1170 720 {lab=ON}
N 830 930 1150 930 {lab=ON}
C {custom_devs/lab1_pin.sym} 830 740 0 1 {name=g1 lab=ON pinnumber=1}
N 980 820 990 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 990 820 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 1160 820 1170 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1160 820 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 900 690 900 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 900 670 0 0 {name=g4 lab=VDD pinnumber=1}
N 900 870 900 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 900 890 0 1 {name=g5 lab=VSS pinnumber=1}
N 1250 870 1250 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1250 870 0 1 {name=g6 lab=VSS pinnumber=1}
N 1250 690 1250 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1250 670 0 1 {name=g7 lab=VDD pinnumber=1}
N 740 690 740 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 740 670 0 1 {name=g8 lab=VDD pinnumber=1}
N 740 870 740 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 740 870 0 1 {name=g9 lab=VSS pinnumber=1}
N 650 820 660 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 650 820 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1450 870 1450 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1450 890 0 1 {name=g11 lab=VSS pinnumber=1}
N 1450 690 1450 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1450 670 0 0 {name=g12 lab=VDD pinnumber=1}
N 1530 820 1540 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1540 820 0 1 {name=g13 lab=VDD,VSS pinnumber=1}
N 1330 760 1330 740 {lab=OP}
N 980 800 1000 800 {lab=OP}
N 980 720 1000 720 {lab=OP}
N 1000 800 1000 720 {lab=OP}
N 1000 950 1000 800 {lab=OP}
N 1000 950 1330 950 {lab=OP}
N 1330 950 1330 760 {lab=OP}
N 1290 760 1330 760 {lab=OP}
N 1330 760 1410 760 {lab=OP}
C {custom_devs/lab1_pin.sym} 1330 740 0 1 {name=g14 lab=OP pinnumber=1}
N 640 760 640 720 {lab=DP}
N 640 800 640 760 {lab=DP}
N 640 800 660 800 {lab=DP}
N 640 720 660 720 {lab=DP}
N 620 760 640 760 {lab=DP}
C {custom_devs/lab1_pin.sym} 620 760 0 0 {name=g15 lab=DP pinnumber=1}
N 1550 800 1550 760 {lab=DN}
N 1550 760 1550 720 {lab=DN}
N 1530 720 1550 720 {lab=DN}
N 1530 800 1550 800 {lab=DN}
N 1550 760 1570 760 {lab=DN}
C {custom_devs/lab1_pin.sym} 1570 760 0 1 {name=g16 lab=DN pinnumber=1}
N 430 730 450 730 {lab=DN}
C {custom_devs/lab1_pin.sym} 450 730 0 1 {name=g17 lab=DN pinnumber=1}
N 430 700 450 700 {lab=DP}
C {custom_devs/lab1_pin.sym} 450 700 0 1 {name=g18 lab=DP pinnumber=1}
N 430 670 450 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 450 670 0 1 {name=g19 lab=VDD,VSS pinnumber=1}
N 410 790 430 790 {lab=ON}
C {custom_devs/lab1_pin.sym} 410 790 0 0 {name=g20 lab=ON pinnumber=1}
N 410 760 430 760 {lab=OP}
C {custom_devs/lab1_pin.sym} 410 760 0 0 {name=g21 lab=OP pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1170 690 0 0 {name=TRY[14:15] spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 980 690 0 1 {name=TRY[12:13] spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 660 690 0 0 {name=TARY[0:5] spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1530 690 0 1 {name=TARY[6:11] spiceprefix=X}
C {devices/ipin.sym} 430 670 0 0 {name=g22 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 430 700 0 0 {name=g23 lab=DP pinnumber=0}
C {devices/ipin.sym} 430 730 0 0 {name=g24 lab=DN pinnumber=0}
C {devices/opin.sym} 430 760 0 0 {name=g25 lab=OP pinnumber=1}
C {devices/opin.sym} 430 790 0 0 {name=g26 lab=ON pinnumber=1}
C {devices/title.sym} 500 580 0 0 {name=l1 author="Kenneth Martin"}
N 900 870 900 890 {lab=VSS}
N 1450 870 1450 890 {lab=VSS}
