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
T {Primarily intended for building dividers at
differnent rates than main clock.
U: 0=>hold current state, 1=> update from inputs
L: 1=> load from LI, 0=> normal operation
D: input for normal operation
Q0: initial value when INIT=1} 990 450 0 0 0.2 0.2 {}
N 230 370 260 370 {lab=CLK}
N 230 310 260 310 {lab=INIT}
N 1960 100 1990 100 {lab=QP}
N 1960 130 1990 130 {lab=QN}
N 200 130 260 130 {lab=VDD,VSS}
N 230 280 260 280 {lab=D}
N 230 240 260 240 {lab=LI}
N 230 210 260 210 {lab=L}
N 1590 650 1610 650 {lab=QN}
N 1590 630 1610 630 {lab=QP}
N 230 180 260 180 {lab=U}
N 710 630 800 630 {lab=DIN}
N 870 640 1000 640 {lab=L0_IN}
N 1100 640 1270 640 {lab=L_0}
N 1520 660 1530 660 {lab=VDD,VSS}
N 630 660 640 660 {lab=VDD,VSS}
N 660 565 660 590 {lab=L}
N 620 620 640 620 {lab=LI}
N 620 640 640 640 {lab=D}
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
N 230 340 260 340 {lab=Q0}
N 990 720 1000 720 {lab=VDD,VSS}
N 980 700 1000 700 {lab=CP,CN}
N 1040 1020 1060 1020 {lab=Q0}
N 1050 1040 1060 1040 {lab=VDD,VSS}
N 1120 1020 1140 1020 {lab=SN}
N 980 680 1000 680 {lab=IP,IN}
N 980 660 1000 660 {lab=SN}
N 1250 700 1270 700 {lab=CN,CP}
N 1260 720 1270 720 {lab=VDD,VSS}
N 1250 680 1270 680 {lab=IP,IN}
N 1250 660 1270 660 {lab=SN}
N 1120 870 1140 870 {lab=CN}
N 1120 850 1140 850 {lab=CP}
N 1050 880 1060 880 {lab=VDD,VSS}
N 1040 860 1060 860 {lab=CLK}
N 1120 950 1140 950 {lab=IN}
N 1120 930 1140 930 {lab=IP}
N 1050 960 1060 960 {lab=VDD,VSS}
N 1040 940 1060 940 {lab=INIT}
C {custom_devs/lab1_pin.sym} 260 370 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 310 0 1 {name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1960 100 0 0 {name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1960 130 0 0 {name=g4 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 130 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 280 0 1 {name=g6 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 240 0 1 {name=g7 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 210 0 1 {name=g8 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 650 0 1 {name=g9 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 630 0 1 {name=g10 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 180 0 1 {name=g11 lab=U pinnumber=1}
C {custom_devs/lab1_wire.sym} 755 630 0 0 {name=g12 lab=DIN pinnumber=1}
C {custom_devs/lab1_wire.sym} 935 640 0 0 {name=g13 lab=L0_IN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1185 640 0 0 {name=g17 lab=L_0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1520 660 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 630 660 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 565 0 1 {name=g22 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 620 0 0 {name=g23 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 640 0 0 {name=g24 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 715 0 1 {name=g25 lab=L_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 810 0 1 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 790 670 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 575 0 1 {name=g28 lab=U pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 720 0 1 {name=g29 lab=N511 pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 340 0 1 {name=g30 lab=Q0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 720 0 0 {name=g36 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 700 0 0 {name=g37 lab=CP,CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1040 1020 0 0 {name=g38 lab=Q0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 1040 0 0 {name=g39 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 1020 0 1 {name=g40 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 680 0 0 {name=g41 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 660 0 0 {name=g42 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 700 0 0 {name=g43 lab=CN,CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 720 0 0 {name=g44 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 680 0 0 {name=g45 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 660 0 0 {name=g46 lab=SN pinnumber=1}
C {custom_devs/ipin.sym} 230 370 0 0 {name=g47 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 230 310 0 0 {name=g48 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 1990 100 0 0 {name=g49 lab=QP pinnumber=1}
C {custom_devs/opin.sym} 1990 130 0 0 {name=g50 lab=QN pinnumber=1}
C {custom_devs/ipin.sym} 230 280 0 0 {name=g51 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 200 130 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 230 210 0 0 {name=g53 lab=L pinnumber=0}
C {custom_devs/ipin.sym} 230 240 0 0 {name=g54 lab=LI pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1530 610 0 0 {name=S2D spiceprefix=X}
C {custom_devs/ipin.sym} 230 180 0 0 {name=g55 lab=U pinnumber=0}
C {diglib28/sym/MXN1_3X1.sym} 640 590 0 0 {name=MX1 spiceprefix=X}
C {diglib28/sym/MXN1_3X1.sym} 800 600 0 0 {name=MX2 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 860 760 0 1 {name=INV_2}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1000 610 0 0 {name=LO}
C {custom_devs/ipin.sym} 230 340 0 0 {name=g56 lab=Q0 pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1060 990 0 0 {name=INV_5}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1270 610 0 0 {name=L1}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1140 870 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 850 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 880 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1060 830 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 1040 860 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 950 0 1 {\{name=g5 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 930 0 1 {\{name=g6 lab=IP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1050 960 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 1060 910 0 0 {name=S2}
C {custom_devs/lab1_pin.sym} 1040 940 0 0 {\{name=g11 lab=INIT pinnumber=1}
N 820 840 840 840 {lab=L0_IN}
N 820 860 840 860 {lab=L_1}
N 830 880 840 880 {lab=VDD,VSS}
N 920 850 940 850 {lab=E}
N 1040 840 1060 840 {lab=E}
C {diglib28/sym/EXOR1_2X1.sym} 840 820 0 0 {name=EXOR}
C {custom_devs/lab1_pin.sym} 820 840 0 0 {\{name=g301 lab=L0_IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 860 0 0 {\{name=g302 lab=L_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 880 0 0 {\{name=g303 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 850 0 1 {\{name=g304 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1040 840 0 0 {\{name=g305 lab=E pinnumber=1}
