v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 140 150 160 150 {lab=IN}
N 2020 120 2050 120 {lab=OUTP}
N 140 120 170 120 {lab=VDD,VSS}
N 2020 150 2050 150 {lab=OUTN}
N 1010 1060 1020 1060 {lab=VDD,VSS}
N 1100 1070 1100 1090 {lab=VSS}
N 1300 570 1300 590 {lab=VDD}
N 1300 730 1300 750 {lab=VSS}
N 1210 720 1220 720 {lab=VDD,VSS}
N 1200 700 1220 700 {lab=OUTP}
N 1200 620 1200 700 {lab=OUTP}
N 1200 620 1220 620 {lab=OUTP}
N 1150 550 1190 550 {lab=OUTP}
N 1190 550 1410 550 {lab=OUTP}
N 1100 910 1100 930 {lab=VDD}
N 670 590 740 590 {lab=IN}
N 970 1040 1020 1040 {lab=TR0}
N 970 960 970 1040 {lab=TR0}
N 970 960 1020 960 {lab=TR0}
N 740 510 820 510 {lab=IN}
N 740 510 740 590 {lab=IN}
N 740 590 820 590 {lab=IN}
N 1010 590 1030 590 {lab=INV0}
N 1010 510 1030 510 {lab=INV0}
N 1010 550 1010 590 {lab=INV0}
N 1010 510 1010 550 {lab=INV0}
N 940 550 1010 550 {lab=INV0}
N 1340 660 1360 660 {lab=OUTN}
N 1140 1000 1410 1000 {lab=OUTN}
N 1020 610 1030 610 {lab=VDD,VSS}
N 1110 620 1110 640 {lab=VSS}
N 1110 460 1110 480 {lab=VDD}
N 900 620 900 640 {lab=VSS}
N 900 460 900 480 {lab=VDD}
N 810 610 820 610 {lab=VDD,VSS}
N 790 1060 800 1060 {lab=VDD,VSS}
N 780 960 780 980 {lab=VSS}
N 780 1020 780 1040 {lab=VDD}
N 780 960 800 960 {lab=VSS}
N 780 1040 800 1040 {lab=VDD}
N 880 900 880 930 {lab=IN}
N 880 1070 880 1100 {lab=IN}
N 740 900 880 900 {lab=IN}
N 740 1100 880 1100 {lab=IN}
N 740 900 740 1100 {lab=IN}
N 920 1000 970 1000 {lab=TR0}
N 740 590 740 900 {lab=IN}
N 1300 780 1300 800 {lab=VDD}
N 1300 940 1300 960 {lab=VSS}
N 1210 930 1220 930 {lab=VDD,VSS}
N 1200 910 1220 910 {lab=OUTN}
N 1200 830 1200 910 {lab=OUTN}
N 1200 830 1220 830 {lab=OUTN}
N 1200 550 1200 620 {lab=OUTP}
N 1200 910 1200 1000 {lab=OUTN}
N 1360 660 1360 1000 {lab=OUTN}
N 1340 870 1380 870 {lab=OUTP}
N 1380 550 1380 870 {lab=OUTP}
C {custom_devs/lab1_pin.sym} 160 150 0 1 {\{name=g1 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 2020 120 0 0 {\{name=g2 lab=OUTP pinnumber=1}
C {custom_devs/lab_pin2.sym} 170 120 0 1 {\{name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 2020 150 0 0 {\{name=g4 lab=OUTN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 1060 0 0 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 1090 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1300 570 0 1 {\{name=g7 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1300 750 0 1 {\{name=g8 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1210 720 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1410 550 0 1 {\{name=g10 lab=OUTP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 910 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 590 0 0 {\{name=g12 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1410 1000 0 1 {\{name=g14 lab=OUTN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1020 610 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 640 0 1 {\{name=g16 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 460 0 1 {\{name=g17 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 640 0 1 {\{name=g18 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 460 0 1 {\{name=g19 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 610 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 140 150 0 0 {\{name=g21 lab=IN pinnumber=0}
C {devices/opin.sym} 2050 120 0 0 {\{name=g22 lab=OUTP pinnumber=1}
C {devices/opin.sym} 2050 150 0 0 {\{name=g23 lab=OUTN pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 820 480 0 0 {name=TARY1[0:1] spiceprefix=X NF=1 $ARRAY=2}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1030 480 0 0 {name=TARY1[2:5] spiceprefix=X $ARRAY=4 NF=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1220 590 0 0 {name=TARY[12:13] spiceprefix=X $ARRAY=1 NF=2}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1020 930 0 0 {name=TARY2[8:11] spiceprefix=X NF=1 $ARRAY=4}
C {devices/ipin.sym} 140 120 0 0 {\{name=g24 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 790 1060 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 800 930 0 0 {name=TARY1[6:7] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/lab_pin2.sym} 780 980 0 1 {\{name=g18 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 1020 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1300 780 0 1 {\{name=g7 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1300 960 0 1 {\{name=g8 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1210 930 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1220 800 0 0 {name=TARY1[14:15] spiceprefix=X $ARRAY=3 NF=1}
C {custom_devs/lab_wire2.sym} 965 550 0 0 {\{name=g20 lab=INV0 pinnumber=1}
C {custom_devs/lab_wire2.sym} 975 960 0 0 {\{name=g20 lab=TR0 pinnumber=1}
