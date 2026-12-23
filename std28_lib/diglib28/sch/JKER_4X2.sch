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
N 300 230 330 230 {lab=CLK}
N 300 170 330 170 {lab=K}
N 300 110 330 110 {lab=VDD,VSS}
N 300 140 330 140 {lab=J}
N 1900 110 1930 110 {lab=QP}
N 300 200 330 200 {lab=R}
N 1900 140 1930 140 {lab=QN}
N 720 560 730 560 {lab=VDD,VSS}
N 710 540 730 540 {lab=CN}
N 710 520 730 520 {lab=CP}
N 710 500 730 500 {lab=RN}
N 580 480 730 480 {lab=JKMXN}
N 930 560 940 560 {lab=VDD,VSS}
N 920 500 940 500 {lab=RN}
N 920 520 940 520 {lab=CN}
N 920 540 940 540 {lab=CP}
N 810 480 940 480 {lab=L0}
N 1190 490 1190 660 {lab=QP}
N 1160 490 1190 490 {lab=QP}
N 1190 490 1230 490 {lab=QP}
N 330 660 1190 660 {lab=QP}
N 330 540 330 660 {lab=QP}
N 330 540 500 540 {lab=QP}
N 1020 480 1050 480 {lab=L1}
N 360 520 360 630 {lab=L1}
N 1050 480 1100 480 {lab=L1}
N 1050 480 1050 630 {lab=L1}
N 360 630 1050 630 {lab=L1}
N 360 520 500 520 {lab=L1}
N 1090 500 1100 500 {lab=VDD,VSS}
N 1160 470 1230 470 {lab=QN}
N 490 560 500 560 {lab=VDD,VSS}
N 480 500 500 500 {lab=J}
N 480 480 500 480 {lab=K}
N 770 850 780 850 {lab=VDD,VSS}
N 760 830 780 830 {lab=R}
N 840 830 860 830 {lab=RN}
N 550 780 560 780 {lab=VDD,VSS}
N 540 740 560 740 {lab=DN}
N 540 760 560 760 {lab=L1}
N 640 750 660 750 {lab=E}
N 840 770 860 770 {lab=CN}
N 840 750 860 750 {lab=CP}
N 770 780 780 780 {lab=VDD,VSS}
N 760 760 780 760 {lab=CLK}
N 760 740 780 740 {lab=E}
C {custom_devs/lab1_pin.sym} 330 230 0 1 {\{name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 170 0 1 {\{name=g2 lab=K pinnumber=1}
C {custom_devs/lab_pin2.sym} 330 110 0 1 {\{name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 140 0 1 {\{name=g4 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 110 0 0 {\{name=g5 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 200 0 1 {\{name=g6 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 140 0 0 {\{name=g7 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 720 560 0 0 {\{name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 540 0 0 {\{name=g12 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 520 0 0 {\{name=g13 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 500 0 0 {\{name=g14 lab=RN pinnumber=1}
C {custom_devs/lab1_wire.sym} 655 480 0 0 {\{name=g15 lab=JKMXN pinnumber=1}
C {custom_devs/lab_pin2.sym} 930 560 0 0 {\{name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 500 0 0 {\{name=g17 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 520 0 0 {\{name=g18 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 540 0 0 {\{name=g19 lab=CP pinnumber=1}
C {custom_devs/lab_wire2.sym} 875 480 0 0 {\{name=g20 lab=L0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1230 490 0 1 {\{name=g21 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 575 0 1 {\{name=g22 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 500 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1230 470 0 1 {\{name=g24 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 490 560 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 500 0 0 {\{name=g31 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 480 0 0 {\{name=g32 lab=K pinnumber=1}
C {diglib28/sym/LTCHSN_4X1.sym} 730 450 0 0 {name=LTCH0}
C {custom_devs/ipin.sym} 300 230 0 0 {\{name=g33 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 300 170 0 0 {\{name=g34 lab=K pinnumber=0}
C {custom_devs/ipin.sym} 300 140 0 0 {\{name=g35 lab=J pinnumber=0}
C {custom_devs/ipin.sym} 300 110 0 0 {\{name=g36 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 1930 110 0 0 {\{name=g37 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 300 200 0 0 {\{name=g38 lab=R pinnumber=0}
C {custom_devs/opin.sym} 1930 140 0 0 {\{name=g39 lab=QN pinnumber=1}
C {diglib28/sym/LTCHSN_4X1.sym} 940 450 0 0 {name=LTCH1}
C {diglib28/sym/JKMX_4X1.sym} 500 450 0 0 {name=JKMX}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {diglib28/sym/S2DIFF_1X2.sym} 1100 450 0 0 {name=S2D1}
C {custom_devs/lab1_pin.sym} 860 830 0 1 {\{name=g28 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 830 0 0 {\{name=g29 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 850 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 780 800 0 0 {name=RINV1}
C {diglib28/sym/EXOR1_2X1.sym} 560 720 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 550 780 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 740 0 0 {\{name=g28 lab=JKMXN pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 760 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 750 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 770 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 750 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 780 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 760 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {diglib28/sym/SE2DIFF_1X2.sym} 780 730 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 760 740 0 0 {\{name=g11 lab=E pinnumber=1}
