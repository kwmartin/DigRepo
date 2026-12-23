v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 120 140 150 140 {lab=A}
N 120 110 150 110 {lab=VDD,VSS}
N 120 160 150 160 {lab=CIN}
N 1980 110 1990 110 {lab=SUM}
N 1980 140 1990 140 {lab=COUT}
N 350 300 350 320 {lab=VDD}
N 510 440 520 440 {lab=VDD,VSS}
N 580 420 600 420 {lab=COUT}
N 250 490 270 490 {lab=A}
N 260 510 270 510 {lab=VDD,VSS}
N 410 470 430 470 {lab=VSS}
N 250 350 270 350 {lab=A}
N 250 390 270 390 {lab=CIN}
N 250 450 270 450 {lab=CIN}
N 350 520 350 540 {lab=N1}
N 410 370 430 370 {lab=NP[0:1]}
N 120 180 150 180 {lab=ZERO}
N 910 540 910 560 {lab=VSS}
N 820 530 830 530 {lab=VDD,VSS}
N 830 250 840 250 {lab=VDD,VSS}
N 810 230 840 230 {lab=A}
N 900 230 930 230 {lab=AN}
N 1080 250 1090 250 {lab=VDD,VSS}
N 1060 230 1090 230 {lab=CIN}
N 1150 230 1180 230 {lab=CINN}
N 910 320 910 340 {lab=VDD}
N 970 490 990 490 {lab=N[0:1]}
N 970 390 990 390 {lab=P[0:1]}
N 810 470 830 470 {lab=A,AN}
N 810 510 830 510 {lab=CIN,CINN}
N 810 410 830 410 {lab=A,AN}
N 810 370 830 370 {lab=CIN,CINN}
N 410 420 520 420 {lab=N1}
N 1180 320 1180 340 {lab=VDD}
N 1080 510 1100 510 {lab=ZB}
N 1090 530 1100 530 {lab=VDD,VSS}
N 1240 490 1260 490 {lab=VSS}
N 1080 370 1100 370 {lab=ZB}
N 1080 410 1100 410 {lab=N2}
N 1080 470 1100 470 {lab=N2}
N 1180 540 1180 560 {lab=SUM}
N 1240 390 1260 390 {lab=NP[2:3]}
N 1080 410 1080 440 {lab=N2}
N 1080 440 1080 470 {lab=N2}
N 1240 440 1260 440 {lab=SUM}
N 970 440 1080 440 {lab=N2}
N 860 650 880 650 {lab=ZERO}
N 940 650 960 650 {lab=ZB}
C {custom_devs/lab1_pin.sym} 150 140 0 1 {\{name=g1 lab=A pinnumber=1}
C {custom_devs/lab_pin2.sym} 150 110 0 1 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 160 0 1 {\{name=g3 lab=CIN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 110 0 0 {\{name=g4 lab=SUM pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 140 0 0 {\{name=g5 lab=COUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 350 300 0 1 {\{name=g24 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 510 440 0 0 {\{name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 600 420 0 1 {\{name=g26 lab=COUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 490 0 0 {\{name=g27 lab=A pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 510 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 430 470 0 1 {\{name=g29 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 350 0 0 {\{name=g30 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 390 0 0 {\{name=g31 lab=CIN pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 450 0 0 {\{name=g32 lab=CIN pinnumber=1}
C {custom_devs/lab1_pin.sym} 350 540 0 1 {\{name=g33 lab=N1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 370 0 1 {\{name=g35 lab=NP[0:1] pinnumber=1}
C {custom_devs/ipin.sym} 120 140 0 0 {\{name=g36 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 120 110 0 0 {\{name=g37 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 120 160 0 0 {\{name=g38 lab=CIN pinnumber=0}
C {custom_devs/opin.sym} 1990 110 0 0 {\{name=g39 lab=SUM pinnumber=1}
C {custom_devs/opin.sym} 1990 140 0 0 {\{name=g40 lab=COUT pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 520 390 0 0 {name=INV0}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 270 320 0 0 {name=TARY[0:1] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 150 180 0 1 {\{name=g3 lab=ZERO pinnumber=1}
C {custom_devs/ipin.sym} 120 180 0 0 {\{name=g38 lab=ZERO pinnumber=0}
C {custom_devs/lab_pin2.sym} 910 560 0 1 {\{name=g5 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 530 0 0 {\{name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 250 0 0 {\{name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 230 0 0 {\{name=g8 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 230 0 1 {\{name=g9 lab=AN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1080 250 0 0 {\{name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 230 0 0 {\{name=g11 lab=CIN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 230 0 1 {\{name=g12 lab=CINN pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 320 0 1 {\{name=g13 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 490 0 1 {\{name=g14 lab=N[0:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 390 0 1 {\{name=g15 lab=P[0:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 470 0 0 {\{name=g16 lab=A,AN pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 510 0 0 {\{name=g17 lab=CIN,CINN pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 410 0 0 {\{name=g18 lab=A,AN pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 370 0 0 {\{name=g19 lab=CINN,CIN pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 840 200 0 0 {name=INV1}
C {diglib28/sym/INV2_1X1.sym} 1090 200 0 0 {name=INV2}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 830 340 0 0 {name=TARY2[0:1] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/lab1_wire.sym} 460 420 0 1 {\{name=g34 lab=N1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 320 0 1 {\{name=g24 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 510 0 0 {\{name=g27 lab=ZB pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 530 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 490 0 1 {\{name=g29 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 370 0 0 {\{name=g30 lab=ZB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 560 0 1 {\{name=g33 lab=SUM pinnumber=1}
C {custom_devs/lab1_pin.sym} 1260 390 0 1 {\{name=g35 lab=NP[2:3] pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 1100 340 0 0 {name=TARY1[0:1] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/lab1_pin.sym} 1260 440 0 1 {\{name=g7 lab=SUM pinnumber=1}
C {custom_devs/lab1_wire.sym} 1000 440 0 1 {\{name=g34 lab=N2 pinnumber=1}
C {diglib28/sym/BUF2_1X1.sym} 880 620 0 0 {name=X1 spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 880 670 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 650 0 0 {\{name=g27 lab=ZERO pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 650 0 1 {\{name=g7 lab=ZB pinnumber=1}
