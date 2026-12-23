v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 230 340 250 340 {lab=CLK}
N 230 280 250 280 {lab=INIT}
N 1970 100 1990 100 {lab=QP}
N 1970 130 1990 130 {lab=QN}
N 230 220 250 220 {lab=VDD,VSS}
N 230 250 250 250 {lab=D}
N 1590 650 1610 650 {lab=QP}
N 1590 630 1610 630 {lab=QN}
N 1100 640 1270 640 {lab=L0}
N 1520 660 1530 660 {lab=VDD,VSS}
N 1370 640 1530 640 {lab=L1}
N 230 310 250 310 {lab=D0}
N 990 720 1000 720 {lab=VDD,VSS}
N 980 700 1000 700 {lab=CP,CN}
N 980 680 1000 680 {lab=INIT,INITN}
N 980 660 1000 660 {lab=D0}
N 1250 700 1270 700 {lab=CN,CP}
N 1260 720 1270 720 {lab=VDD,VSS}
N 1250 680 1270 680 {lab=INIT,INITN}
N 1250 660 1270 660 {lab=D0}
N 870 660 880 660 {lab=VDD,VSS}
N 860 640 880 640 {lab=D}
N 940 640 1000 640 {lab=DN}
N 1230 810 1240 810 {lab=VDD,VSS}
N 1230 790 1240 790 {lab=INIT}
N 1300 790 1320 790 {lab=INITN}
N 1010 890 1020 890 {lab=VDD,VSS}
N 1000 850 1020 850 {lab=DN}
N 1000 870 1020 870 {lab=L_1}
N 1100 860 1120 860 {lab=E}
N 1300 880 1320 880 {lab=CN}
N 1300 860 1320 860 {lab=CP}
N 1230 890 1240 890 {lab=VDD,VSS}
N 1220 870 1240 870 {lab=CLK}
N 1220 850 1240 850 {lab=E}
C {custom_devs/lab1_pin.sym} 250 340 0 1 {\{name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 280 0 1 {\{name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1970 100 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1970 130 0 0 {\{name=g4 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 220 0 1 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 250 0 1 {\{name=g6 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 650 0 1 {\{name=g7 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1610 630 0 1 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1185 640 0 0 {\{name=g12 lab=L0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1520 660 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 1450 640 0 0 {\{name=g16 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 310 0 1 {\{name=g17 lab=D0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 720 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 700 0 0 {\{name=g24 lab=CP,CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 680 0 0 {\{name=g25 lab=INIT,INITN pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 660 0 0 {\{name=g26 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 700 0 0 {\{name=g27 lab=CN,CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 720 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 680 0 0 {\{name=g29 lab=INIT,INITN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 660 0 0 {\{name=g30 lab=D0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 660 0 0 {\{name=g31 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 640 0 0 {\{name=g32 lab=D pinnumber=1}
C {custom_devs/lab1_wire.sym} 970 640 0 0 {\{name=g33 lab=DN pinnumber=1}
C {devices/ipin.sym} 230 340 0 0 {\{name=g34 lab=CLK pinnumber=0}
C {devices/ipin.sym} 230 280 0 0 {\{name=g35 lab=INIT pinnumber=0}
C {devices/opin.sym} 1990 100 0 0 {\{name=g36 lab=QP pinnumber=1}
C {devices/opin.sym} 1990 130 0 0 {\{name=g37 lab=QN pinnumber=1}
C {devices/ipin.sym} 230 250 0 0 {\{name=g38 lab=D pinnumber=0}
C {devices/ipin.sym} 230 220 0 0 {\{name=g39 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1530 610 0 0 {name=S2D}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1000 610 0 0 {name=LO}
C {devices/ipin.sym} 230 310 0 0 {\{name=g40 lab=D0 pinnumber=0}
C {cstmdig28/sym/LTCHSN_6X1.sym} 1270 610 0 0 {name=L1}
C {diglib28/sym/INV2_1X1.sym} 880 610 0 0 {name=INV_4}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 1230 810 0 0 {\{name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1230 790 0 0 {\{name=g9 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 790 0 1 {\{name=g11 lab=INITN pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 1240 760 0 0 {name=RINV}
C {diglib28/sym/EXOR1_2X1.sym} 1020 830 0 0 {name=EXOR}
C {custom_devs/lab_pin2.sym} 1010 890 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 850 0 0 {\{name=g28 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 870 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 860 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 880 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 860 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 890 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 870 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 850 0 0 {\{name=g11 lab=E pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1240 840 0 0 {name=S2}
