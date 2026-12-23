v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 230 370 250 370 {lab=CLK}
N 230 310 250 310 {lab=INIT}
N 230 220 250 220 {lab=VDD,VSS}
N 230 280 250 280 {lab=D}
N 1590 650 1610 650 {lab=QP}
N 1590 630 1610 630 {lab=QN}
N 230 250 250 250 {lab=U}
N 870 640 1000 640 {lab=L0_IN}
N 1100 640 1270 640 {lab=L_0}
N 1520 660 1530 660 {lab=VDD,VSS}
N 1370 640 1430 640 {lab=L_1}
N 1430 640 1530 640 {lab=L_1}
N 1430 640 1430 790 {lab=L_1}
N 860 790 1430 790 {lab=L_1}
N 860 810 870 810 {lab=VDD,VSS}
N 790 670 800 670 {lab=VDD,VSS}
N 820 575 820 600 {lab=U}
N 760 790 800 790 {lab=N511}
N 760 650 760 790 {lab=N511}
N 760 650 800 650 {lab=N511}
N 230 340 250 340 {lab=Q0}
N 990 720 1000 720 {lab=VDD,VSS}
N 980 700 1000 700 {lab=CP,CN}
N 980 680 1000 680 {lab=IP,IN}
N 980 660 1000 660 {lab=Q0}
N 1250 700 1270 700 {lab=CN,CP}
N 1260 720 1270 720 {lab=VDD,VSS}
N 1250 680 1270 680 {lab=IP,IN}
N 1250 660 1270 660 {lab=Q0}
N 780 630 800 630 {lab=D}
N 1980 120 2000 120 {lab=QP}
N 1980 150 2000 150 {lab=QN}
N 1120 910 1140 910 {lab=CN}
N 1120 890 1140 890 {lab=CP}
N 1050 920 1060 920 {lab=VDD,VSS}
N 1040 900 1060 900 {lab=CLK}
N 1120 990 1140 990 {lab=CN}
N 1120 970 1140 970 {lab=IP}
N 1050 1000 1060 1000 {lab=VDD,VSS}
N 1040 980 1060 980 {lab=INIT}
C {custom_devs/lab1_pin.sym} 250 370 0 1 {\{name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 310 0 1 {\{name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 220 0 1 {\{name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 280 0 1 {\{name=g4 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 650 0 1 {\{name=g5 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 630 0 1 {\{name=g6 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 250 0 1 {\{name=g7 lab=U pinnumber=1}
C {custom_devs/lab1_wire.sym} 935 640 0 0 {\{name=g8 lab=L0_IN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1185 640 0 0 {\{name=g12 lab=L_0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1520 660 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 715 0 1 {\{name=g16 lab=L_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 810 0 1 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 670 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 575 0 1 {\{name=g19 lab=U pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 720 0 1 {\{name=g20 lab=N511 pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 340 0 1 {\{name=g21 lab=Q0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 720 0 0 {\{name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 700 0 0 {\{name=g28 lab=CP,CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 680 0 0 {\{name=g29 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 660 0 0 {\{name=g30 lab=Q0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 700 0 0 {\{name=g31 lab=CN,CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 720 0 0 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 680 0 0 {\{name=g33 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 660 0 0 {\{name=g34 lab=Q0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 630 0 0 {\{name=g35 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 120 0 0 {\{name=g36 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1980 150 0 0 {\{name=g37 lab=QN pinnumber=1}
C {devices/ipin.sym} 230 370 0 0 {\{name=g38 lab=CLK pinnumber=0}
C {devices/ipin.sym} 230 310 0 0 {\{name=g39 lab=INIT pinnumber=0}
C {devices/ipin.sym} 230 280 0 0 {\{name=g40 lab=D pinnumber=0}
C {devices/ipin.sym} 230 220 0 0 {\{name=g41 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1530 610 0 0 {name=S2D}
C {devices/ipin.sym} 230 250 0 0 {\{name=g42 lab=U pinnumber=0}
C {diglib28/sym/MXN1_3X1.sym} 800 600 0 0 {name=MX2 MODEL=DG_MXN2_3X1}
C {diglib28/sym/INV2_1X1.sym} 860 760 0 1 {name=INV_2}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1000 610 0 0 {name=LO}
C {devices/ipin.sym} 230 340 0 0 {\{name=g43 lab=Q0 pinnumber=0}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1270 610 0 0 {name=L1}
C {devices/opin.sym} 2000 120 0 0 {\{name=g44 lab=QP pinnumber=1}
C {devices/opin.sym} 2000 150 0 0 {\{name=g45 lab=QN pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1140 910 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 890 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 920 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1060 870 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 1040 900 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 990 0 1 {\{name=g5 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 970 0 1 {\{name=g6 lab=IP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 1000 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 1060 950 0 0 {name=S2}
C {custom_devs/lab1_pin.sym} 1040 980 0 0 {\{name=g11 lab=INIT pinnumber=1}
N 820 880 840 880 {lab=L0_IN}
N 820 900 840 900 {lab=L_1}
N 830 920 840 920 {lab=VDD,VSS}
N 920 890 940 890 {lab=E}
N 1040 880 1060 880 {lab=E}
C {diglib28/sym/EXOR1_2X1.sym} 840 860 0 0 {name=EXOR}
C {custom_devs/lab1_pin.sym} 820 880 0 0 {\{name=g301 lab=L0_IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 900 0 0 {\{name=g302 lab=L_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 920 0 0 {\{name=g303 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 890 0 1 {\{name=g304 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1040 880 0 0 {\{name=g305 lab=E pinnumber=1}
