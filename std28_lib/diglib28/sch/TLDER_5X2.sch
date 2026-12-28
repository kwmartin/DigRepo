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
N 750 530 770 530 {lab=D}
N 750 550 770 550 {lab=T}
N 300 170 330 170 {lab=D}
N 300 110 330 110 {lab=VDD,VSS}
N 300 140 330 140 {lab=L}
N 1900 110 1930 110 {lab=QP}
N 300 230 330 230 {lab=R}
N 1900 140 1930 140 {lab=QN}
N 990 590 1000 590 {lab=VDD,VSS}
N 760 610 770 610 {lab=VDD,VSS}
N 980 570 1000 570 {lab=CN}
N 980 550 1000 550 {lab=CP}
N 980 530 1000 530 {lab=RN}
N 850 510 1000 510 {lab=TLDMXN}
N 1200 590 1210 590 {lab=VDD,VSS}
N 1190 530 1210 530 {lab=RN}
N 1190 550 1210 550 {lab=CN}
N 1190 570 1210 570 {lab=CP}
N 1080 510 1210 510 {lab=L0}
N 640 570 770 570 {lab=QP}
N 640 570 640 680 {lab=QP}
N 640 680 1450 680 {lab=QP}
N 1450 520 1450 680 {lab=QP}
N 1430 520 1450 520 {lab=QP}
N 1450 520 1500 520 {lab=QP}
N 680 590 770 590 {lab=L1}
N 680 590 680 650 {lab=L1}
N 680 650 1320 650 {lab=L1}
N 1320 510 1320 650 {lab=L1}
N 1320 510 1370 510 {lab=L1}
N 1290 510 1320 510 {lab=L1}
N 300 200 330 200 {lab=T}
N 750 510 770 510 {lab=L}
N 1360 530 1370 530 {lab=VDD,VSS}
N 1430 500 1500 500 {lab=QN}
N 300 260 330 260 {lab=CLK}
N 1080 880 1090 880 {lab=VDD,VSS}
N 1070 860 1090 860 {lab=R}
N 1150 860 1170 860 {lab=RN}
N 860 810 870 810 {lab=VDD,VSS}
N 850 770 870 770 {lab=DN}
N 850 790 870 790 {lab=L1}
N 950 780 970 780 {lab=E}
N 1150 800 1170 800 {lab=CN}
N 1150 780 1170 780 {lab=CP}
N 1080 810 1090 810 {lab=VDD,VSS}
N 1070 790 1090 790 {lab=CLK}
N 1070 770 1090 770 {lab=E}
C {custom_devs/lab1_pin.sym} 750 530 0 0 {\{name=g1 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 550 0 0 {\{name=g2 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 170 0 1 {\{name=g3 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 330 110 0 1 {\{name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 140 0 1 {\{name=g5 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 110 0 0 {\{name=g6 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 230 0 1 {\{name=g7 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 140 0 0 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 590 0 0 {\{name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 610 0 0 {\{name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 570 0 0 {\{name=g14 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 550 0 0 {\{name=g15 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 530 0 0 {\{name=g16 lab=RN pinnumber=1}
C {custom_devs/lab1_wire.sym} 925 510 0 0 {\{name=g17 lab=TLDMXN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1200 590 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 530 0 0 {\{name=g19 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 550 0 0 {\{name=g20 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 570 0 0 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_wire.sym} 1145 510 0 0 {\{name=g22 lab=L0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1500 520 0 1 {\{name=g23 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 620 0 1 {\{name=g24 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 200 0 1 {\{name=g25 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 510 0 0 {\{name=g26 lab=L pinnumber=1}
C {custom_devs/lab_pin2.sym} 1360 530 0 0 {\{name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1500 500 0 1 {\{name=g28 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 260 0 1 {\{name=g34 lab=CLK pinnumber=1}
C {diglib28/sym/LTCHSN_4X1.sym} 1000 480 0 0 {name=LTCH0}
C {custom_devs/ipin.sym} 300 170 0 0 {\{name=g35 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 300 140 0 0 {\{name=g36 lab=L pinnumber=0}
C {custom_devs/ipin.sym} 300 110 0 0 {\{name=g37 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 1930 110 0 0 {\{name=g38 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 300 230 0 0 {\{name=g39 lab=R pinnumber=0}
C {custom_devs/opin.sym} 1930 140 0 0 {\{name=g40 lab=QN pinnumber=1}
C {diglib28/sym/LTCHSN_4X1.sym} 1210 480 0 0 {name=LTCH1}
C {custom_devs/ipin.sym} 300 200 0 0 {\{name=g41 lab=T pinnumber=0}
C {diglib28/sym/TLDMXN_5X1.sym} 770 480 0 0 {name=TMXN MODEL=DG_TLDMXN_5X1}
C {diglib28/sym/S2DIFF_1X2.sym} 1370 480 0 0 {name=S2D}
C {custom_devs/ipin.sym} 300 260 0 0 {\{name=g42 lab=CLK pinnumber=0}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1170 860 0 1 {\{name=g28 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 860 0 0 {\{name=g29 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 1080 880 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 1090 830 0 0 {name=RINV}
C {diglib28/sym/EXOR1_2X1.sym} 870 750 0 0 {name=EXOR}
C {custom_devs/lab_pin2.sym} 860 810 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 770 0 0 {\{name=g28 lab=TLDMXN pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 790 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 780 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 800 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 780 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1080 810 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 790 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 770 0 0 {\{name=g11 lab=E pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1090 760 0 0 {name=S2}
