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
N 140 150 160 150 {lab=IN}
N 120 190 150 190 {lab=OUTP}
N 140 120 170 120 {lab=VDD,VSS}
N 120 220 150 220 {lab=OUTN}
N 730 800 740 800 {lab=VDD,VSS}
N 820 810 820 830 {lab=VSS}
N 870 290 910 290 {lab=OUTP}
N 820 650 820 670 {lab=VDD}
N 390 330 460 330 {lab=IN}
N 690 780 740 780 {lab=TR0}
N 690 700 690 780 {lab=TR0}
N 690 700 740 700 {lab=TR0}
N 460 250 540 250 {lab=IN}
N 460 250 460 330 {lab=IN}
N 460 330 540 330 {lab=IN}
N 730 330 750 330 {lab=INV0}
N 730 250 750 250 {lab=INV0}
N 730 290 730 330 {lab=INV0}
N 730 250 730 290 {lab=INV0}
N 660 290 730 290 {lab=INV0}
N 740 350 750 350 {lab=VDD,VSS}
N 830 360 830 380 {lab=VSS}
N 830 200 830 220 {lab=VDD}
N 620 360 620 380 {lab=VSS}
N 620 200 620 220 {lab=VDD}
N 530 350 540 350 {lab=VDD,VSS}
N 510 800 520 800 {lab=VDD,VSS}
N 500 700 500 720 {lab=VSS}
N 500 760 500 780 {lab=VDD}
N 500 700 520 700 {lab=VSS}
N 500 780 520 780 {lab=VDD}
N 600 640 600 670 {lab=IN}
N 600 810 600 840 {lab=IN}
N 460 640 600 640 {lab=IN}
N 460 840 600 840 {lab=IN}
N 460 640 460 840 {lab=IN}
N 640 740 690 740 {lab=TR0}
N 460 330 460 640 {lab=IN}
N 860 740 910 740 {lab=OUTN}
C {custom_devs/lab1_pin.sym} 160 150 0 1 {\{name=g1 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 120 190 0 0 {\{name=g2 lab=OUTP pinnumber=1}
C {custom_devs/lab_pin2.sym} 170 120 0 1 {\{name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 120 220 0 0 {\{name=g4 lab=OUTN pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 800 0 0 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 830 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 290 0 1 {\{name=g10 lab=OUTP pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 650 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 330 0 0 {\{name=g12 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 740 0 1 {\{name=g14 lab=OUTN pinnumber=1}
C {custom_devs/lab_pin2.sym} 740 350 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 380 0 1 {\{name=g16 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 200 0 1 {\{name=g17 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 380 0 1 {\{name=g18 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 200 0 1 {\{name=g19 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 350 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 140 150 0 0 {\{name=g21 lab=IN pinnumber=0}
C {custom_devs/opin.sym} 150 190 0 0 {\{name=g22 lab=OUTP pinnumber=1}
C {custom_devs/opin.sym} 150 220 0 0 {\{name=g23 lab=OUTN pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 540 220 0 0 {name=TARY1[0] spiceprefix=X NF=1 $ARRAY=2}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 750 220 0 0 {name=TARY1[2:3] spiceprefix=X $ARRAY=2 NF=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 740 670 0 0 {name=TARY2[8:9] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/ipin.sym} 140 120 0 0 {\{name=g24 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 510 800 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 520 670 0 0 {name=TARY1[6] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/lab_pin2.sym} 500 720 0 1 {\{name=g18 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 500 760 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab_wire2.sym} 685 290 0 0 {\{name=g20 lab=INV0 pinnumber=1}
C {custom_devs/lab_wire2.sym} 695 700 0 0 {\{name=g20 lab=TR0 pinnumber=1}
