v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
T {4} 54.375 25 0 0 0.2 0.2 {font=Monospace}
N 350 170 380 170 {lab=CLK}
N 350 200 380 200 {lab=R}
N 1980 100 2000 100 {lab=QP}
N 1980 130 2000 130 {lab=QN}
N 350 90 370 90 {lab=VDD,VSS}
N 350 130 380 130 {lab=T}
N 690 990 1520 990 {lab=QP}
N 1520 830 1520 990 {lab=QP}
N 690 830 720 830 {lab=QP}
N 690 830 690 990 {lab=QP}
N 1500 830 1520 830 {lab=QP}
N 1520 830 1560 830 {lab=QP}
N 1500 810 1560 810 {lab=QN}
N 790 820 910 820 {lab=DD}
N 740 750 740 780 {lab=T}
N 690 810 720 810 {lab=L1}
N 690 700 690 810 {lab=L1}
N 690 700 1390 700 {lab=L1}
N 1270 820 1390 820 {lab=L1}
N 1390 700 1390 820 {lab=L1}
N 1390 820 1440 820 {lab=L1}
N 890 840 910 840 {lab=RN}
N 890 860 910 860 {lab=CP}
N 890 880 910 880 {lab=CN}
N 1170 840 1190 840 {lab=RN}
N 1170 860 1190 860 {lab=CN}
N 1170 880 1190 880 {lab=CP}
N 990 820 1190 820 {lab=L0}
N 900 900 910 900 {lab=VDD,VSS}
N 1180 900 1190 900 {lab=VDD,VSS}
N 710 850 720 850 {lab=VDD,VSS}
N 1430 840 1440 840 {lab=VDD,VSS}
N 990 1190 1000 1190 {lab=VDD,VSS}
N 980 1170 1000 1170 {lab=R}
N 1060 1170 1080 1170 {lab=RN}
N 770 1120 780 1120 {lab=VDD,VSS}
N 760 1080 780 1080 {lab=DD}
N 760 1100 780 1100 {lab=L1}
N 860 1090 880 1090 {lab=E}
N 1060 1110 1080 1110 {lab=CN}
N 1060 1090 1080 1090 {lab=CP}
N 990 1120 1000 1120 {lab=VDD,VSS}
N 980 1100 1000 1100 {lab=CLK}
N 980 1080 1000 1080 {lab=E}
C {custom_devs/lab1_pin.sym} 380 170 0 1 {\{name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 200 0 1 {\{name=g2 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 100 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 130 0 0 {\{name=g4 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 370 90 0 1 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 130 0 1 {\{name=g6 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 1560 830 0 1 {\{name=g7 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1560 810 0 1 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab1_wire.sym} 850 820 0 0 {\{name=g9 lab=DD pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 750 0 1 {\{name=g10 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 1390 780 0 1 {\{name=g11 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 840 0 0 {\{name=g12 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 860 0 0 {\{name=g13 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 880 0 0 {\{name=g14 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 840 0 0 {\{name=g15 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 860 0 0 {\{name=g16 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 880 0 0 {\{name=g17 lab=CP pinnumber=1}
C {custom_devs/lab1_wire.sym} 1090 820 0 0 {\{name=g18 lab=L0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 900 0 0 {\{name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 900 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 710 850 0 0 {\{name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1430 840 0 0 {\{name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 1170 0 1 {\{name=g28 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 1170 0 0 {\{name=g29 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 1190 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 350 170 0 0 {\{name=g31 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 350 200 0 0 {\{name=g32 lab=R pinnumber=0}
C {custom_devs/opin.sym} 2000 100 0 0 {\{name=g33 lab=QP pinnumber=1}
C {custom_devs/opin.sym} 2000 130 0 0 {\{name=g34 lab=QN pinnumber=1}
C {custom_devs/ipin.sym} 350 130 0 0 {\{name=g35 lab=T pinnumber=0}
C {custom_devs/ipin.sym} 350 90 0 0 {\{name=g36 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1440 790 0 0 {name=S2D1}
C {diglib28/sym/MXN1_3X1.sym} 720 780 0 0 {name=MXN MODEL=DG_MXN2_3X1}
C {diglib28/sym/LTCHSN_4X1.sym} 910 790 0 0 {name=LTCH0}
C {diglib28/sym/LTCHSN_4X1.sym} 1190 790 0 0 {name=LTCH1}
C {diglib28/sym/INV2_1X1.sym} 1000 1140 0 0 {name=RINV}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {diglib28/sym/EXOR1_2X1.sym} 780 1060 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 770 1120 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 1080 0 0 {\{name=g28 lab=DD pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 1100 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 1090 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 1110 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 1090 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 1120 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 1100 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {diglib28/sym/SE2DIFF_1X2.sym} 1000 1070 0 0 {name=S2D2}
C {custom_devs/lab1_pin.sym} 980 1080 0 0 {\{name=g11 lab=E pinnumber=1}
