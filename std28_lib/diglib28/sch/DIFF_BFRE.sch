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
N 360 200 380 200 {lab=DN}
N 360 170 380 170 {lab=DP}
N 360 140 380 140 {lab=VDD,VSS}
N 350 300 370 300 {lab=ON}
N 350 270 370 270 {lab=OP}
N 850 960 860 960 {lab=VDD,VSS}
N 940 970 940 990 {lab=VSS}
N 1140 470 1140 490 {lab=VDD}
N 1140 630 1140 650 {lab=VSS}
N 1050 620 1060 620 {lab=VDD,VSS}
N 1040 600 1060 600 {lab=OP}
N 1040 520 1040 600 {lab=OP}
N 1040 520 1060 520 {lab=OP}
N 990 450 1030 450 {lab=OP}
N 1030 450 1250 450 {lab=OP}
N 940 810 940 830 {lab=VDD}
N 840 940 860 940 {lab=INTP}
N 840 860 840 940 {lab=INTP}
N 840 860 860 860 {lab=INTP}
N 850 490 870 490 {lab=INTN}
N 850 410 870 410 {lab=INTN}
N 850 450 850 490 {lab=INTN}
N 850 410 850 450 {lab=INTN}
N 1180 560 1200 560 {lab=ON}
N 980 900 1250 900 {lab=ON}
N 860 510 870 510 {lab=VDD,VSS}
N 950 520 950 540 {lab=VSS}
N 950 360 950 380 {lab=VDD}
N 1140 680 1140 700 {lab=VDD}
N 1140 840 1140 860 {lab=VSS}
N 1050 830 1060 830 {lab=VDD,VSS}
N 1040 810 1060 810 {lab=ON}
N 1040 730 1040 810 {lab=ON}
N 1040 730 1060 730 {lab=ON}
N 1040 450 1040 520 {lab=OP}
N 1040 810 1040 900 {lab=ON}
N 1200 560 1200 900 {lab=ON}
N 1180 770 1220 770 {lab=OP}
N 1220 450 1220 770 {lab=OP}
N 571.25 540 581.25 540 {lab=VDD,VSS}
N 681.25 240 701.25 240 {lab=E}
N 690 260 700 260 {lab=VDD,VSS}
N 760 240 780 240 {lab=EN}
N 660 550 660 570 {lab=VSS}
N 720 400 740 400 {lab=VDD}
N 591.25 990 601.25 990 {lab=VDD,VSS}
N 680 1000 680 1020 {lab=INTP}
N 660 330 780 330 {lab=INTN}
N 720 450 850 450 {lab=INTN}
N 780 330 780 450 {lab=INTN}
N 660 330 660 350 {lab=INTN}
N 560 520 580 520 {lab=E}
N 580 870 600 870 {lab=DN}
N 720 500 740 500 {lab=SN}
N 580 930 600 930 {lab=DN}
N 580 970 600 970 {lab=EN}
N 580 830 600 830 {lab=EN}
N 560 420 580 420 {lab=DP}
N 560 480 580 480 {lab=DP}
N 560 380 580 380 {lab=E}
N 680 780 680 800 {lab=VDD}
N 740 850 760 850 {lab=SP}
N 740 950 760 950 {lab=VSS}
N 680 1020 790 1020 {lab=INTP}
N 790 900 790 1020 {lab=INTP}
N 740 900 790 900 {lab=INTP}
N 790 900 840 900 {lab=INTP}
N 360 230 380 230 {lab=E}
C {custom_devs/lab1_pin.sym} 380 200 0 1 {\{name=g17 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 170 0 1 {\{name=g18 lab=DP pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 140 0 1 {\{name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 350 300 0 0 {\{name=g20 lab=ON pinnumber=1}
C {custom_devs/lab1_pin.sym} 350 270 0 0 {\{name=g21 lab=OP pinnumber=1}
C {devices/ipin.sym} 360 140 0 0 {\{name=g22 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 360 170 0 0 {\{name=g23 lab=DP pinnumber=0}
C {devices/ipin.sym} 360 200 0 0 {\{name=g24 lab=DN pinnumber=0}
C {devices/opin.sym} 370 270 0 0 {\{name=g25 lab=OP pinnumber=1}
C {devices/opin.sym} 370 300 0 0 {\{name=g26 lab=ON pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 850 960 0 0 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 990 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 470 0 1 {\{name=g7 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 650 0 1 {\{name=g8 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 620 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 450 0 1 {\{name=g10 lab=OP pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 810 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 900 0 1 {\{name=g14 lab=ON pinnumber=1}
C {custom_devs/lab_pin2.sym} 860 510 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 540 0 1 {\{name=g16 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 360 0 1 {\{name=g17 lab=VDD pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 870 380 0 0 {name=TARY3 spiceprefix=X $ARRAY=2}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1060 490 0 0 {name=TARY[12:13] spiceprefix=X $ARRAY=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 860 830 0 0 {name=TARY8 spiceprefix=X $ARRAY=2}
C {custom_devs/lab_pin2.sym} 1140 680 0 1 {\{name=g7 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 860 0 1 {\{name=g8 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 830 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1060 700 0 0 {name=TARY1[14:15] spiceprefix=X $ARRAY=2}
C {custom_devs/lab_wire2.sym} 755 900 0 0 {\{name=g20 lab=INTP pinnumber=1}
C {custom_devs/lab_pin2.sym} 571.25 540 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 580 350 0 0 {name=TARY1 spiceprefix=X $ARRAY=1}
C {diglib28/sym/INV2_1X1.sym} 700 210 0 0 {name=X1}
C {custom_devs/lab1_pin.sym} 681.25 240 0 0 {\{name=g30 lab=E pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 260 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 240 0 1 {\{name=g10 lab=EN pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 570 0 1 {\{name=g16 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 740 400 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 561.25 420 0 0 {\{name=g30 lab=DP pinnumber=1}
C {custom_devs/lab_pin2.sym} 591.25 990 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 600 800 0 0 {name=TARY2 spiceprefix=X $ARRAY=1}
C {custom_devs/lab1_pin.sym} 571.25 2210 0 0 {\{name=g27 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 581.25 970 0 0 {\{name=g30 lab=EN pinnumber=1}
C {custom_devs/lab1_pin.sym} 561.25 520 0 0 {\{name=g30 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 500 0 1 {\{name=g14 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 581.25 930 0 0 {\{name=g30 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 581.25 870 0 0 {\{name=g30 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 581.25 830 0 0 {\{name=g30 lab=EN pinnumber=1}
C {custom_devs/lab1_pin.sym} 561.25 480 0 0 {\{name=g30 lab=DP pinnumber=1}
C {custom_devs/lab1_pin.sym} 561.25 380 0 0 {\{name=g30 lab=E pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 780 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 850 0 1 {\{name=g14 lab=SP pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 950 0 1 {\{name=g23 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 735 450 0 0 {\{name=g20 lab=INTN pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 230 0 1 {\{name=g17 lab=E pinnumber=1}
C {devices/ipin.sym} 360 230 0 0 {\{name=g24 lab=E pinnumber=0}
