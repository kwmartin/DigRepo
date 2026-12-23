v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 230 300 260 300 {lab=CLK}
N 230 260 260 260 {lab=R}
N 1960 100 1990 100 {lab=QP}
N 1960 130 1990 130 {lab=QN}
N 200 130 260 130 {lab=VDD,VSS}
N 230 220 260 220 {lab=D}
N 1610 650 1610 800 {lab=QP}
N 760 800 1610 800 {lab=QP}
N 760 650 760 800 {lab=QP}
N 760 650 800 650 {lab=QP}
N 1590 650 1610 650 {lab=QP}
N 1610 650 1660 650 {lab=QP}
N 1590 630 1660 630 {lab=QN}
N 230 180 260 180 {lab=U}
N 870 640 1020 640 {lab=D0}
N 1270 660 1290 660 {lab=RN}
N 1270 680 1290 680 {lab=CN}
N 1270 700 1290 700 {lab=CP}
N 1000 700 1020 700 {lab=CN}
N 1000 680 1020 680 {lab=CP}
N 1000 660 1020 660 {lab=RN}
N 1100 640 1290 640 {lab=L0}
N 1010 720 1020 720 {lab=VDD,VSS}
N 1280 720 1290 720 {lab=VDD,VSS}
N 1520 660 1530 660 {lab=VDD,VSS}
N 1370 640 1530 640 {lab=L1}
N 790 670 800 670 {lab=VDD,VSS}
N 820 575 820 600 {lab=U}
N 780 630 800 630 {lab=D}
N 1100 980 1130 980 {lab=RN}
N 1030 1000 1040 1000 {lab=VDD,VSS}
N 1100 890 1120 890 {lab=CN}
N 1100 870 1120 870 {lab=CP}
N 1030 900 1040 900 {lab=VDD,VSS}
N 1020 880 1040 880 {lab=CLK}
N 1020 980 1040 980 {lab=R}
N 740 870 760 870 {lab=D0}
N 740 890 760 890 {lab=L1}
N 750 910 760 910 {lab=VDD,VSS}
N 840 880 860 880 {lab=E}
N 1020 860 1040 860 {lab=E}
C {custom_devs/lab1_pin.sym} 260 300 0 1 {\{name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 260 0 1 {\{name=g2 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1960 100 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1960 130 0 0 {\{name=g4 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 130 0 1 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 220 0 1 {\{name=g6 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1660 650 0 1 {\{name=g7 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1660 630 0 1 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 180 0 1 {\{name=g9 lab=U pinnumber=1}
C {custom_devs/lab1_wire.sym} 945 640 0 0 {\{name=g10 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 660 0 0 {\{name=g14 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 680 0 0 {\{name=g15 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 700 0 0 {\{name=g16 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 700 0 0 {\{name=g17 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 680 0 0 {\{name=g18 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 660 0 0 {\{name=g19 lab=RN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1195 640 0 0 {\{name=g20 lab=L0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 720 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1280 720 0 0 {\{name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1520 660 0 0 {\{name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 1450 640 0 0 {\{name=g26 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 670 0 0 {\{name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 575 0 1 {\{name=g28 lab=U pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 630 0 0 {\{name=g29 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 980 0 1 {\{name=g30 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 980 0 0 {\{name=g31 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 1000 0 0 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {devices/ipin.sym} 230 300 0 0 {\{name=g33 lab=CLK pinnumber=0}
C {devices/ipin.sym} 230 260 0 0 {\{name=g34 lab=R pinnumber=0}
C {devices/opin.sym} 1990 100 0 0 {\{name=g35 lab=QP pinnumber=1}
C {devices/opin.sym} 1990 130 0 0 {\{name=g36 lab=QN pinnumber=1}
C {devices/ipin.sym} 230 220 0 0 {\{name=g37 lab=D pinnumber=0}
C {devices/ipin.sym} 200 130 0 0 {\{name=g38 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1530 610 0 0 {name=S2D}
C {devices/ipin.sym} 230 180 0 0 {\{name=g39 lab=U pinnumber=0}
C {diglib28/sym/MXN1_3X1.sym} 800 600 0 0 {name=MX MODEL=DG_MXN2_3X1}
C {diglib28/sym/INV2_1X1.sym} 1040 950 0 0 {name=RINV}
C {diglib28/sym/LTCHSN_4X1.sym} 1020 610 0 0 {name=LTCH0}
C {diglib28/sym/LTCHSN_4X1.sym} 1290 610 0 0 {name=LTCH_2}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1120 890 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 870 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 900 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1040 850 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 1020 880 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 760 850 0 0 {name=EXOR}
C {custom_devs/lab1_pin.sym} 740 870 0 0 {\{name=g301 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 890 0 0 {\{name=g302 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 910 0 0 {\{name=g303 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 880 0 1 {\{name=g304 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 860 0 0 {\{name=g305 lab=E pinnumber=1}
