v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 210 90 240 90 {lab=VDD,VSS}
N 210 120 240 120 {lab=D}
N 2000 90 2030 90 {lab=QP}
N 210 150 240 150 {lab=S}
N 2000 130 2030 130 {lab=QN}
N 210 180 240 180 {lab=CLK}
N 1100 510 1120 510 {lab=SN}
N 910 570 920 570 {lab=VDD,VSS}
N 900 550 920 550 {lab=CN}
N 1110 570 1120 570 {lab=VDD,VSS}
N 1100 550 1120 550 {lab=CP}
N 1100 530 1120 530 {lab=CN}
N 900 530 920 530 {lab=CP}
N 900 510 920 510 {lab=SN}
N 1000 490 1120 490 {lab=L0}
N 900 490 920 490 {lab=D}
N 1200 490 1310 490 {lab=L1}
N 1300 510 1310 510 {lab=VDD,VSS}
N 1160 760 1170 760 {lab=VDD,VSS}
N 1140 740 1170 740 {lab=S}
N 1230 740 1260 740 {lab=SN}
N 1370 480 1390 480 {lab=QP}
N 1370 500 1390 500 {lab=QN}
N 940 680 950 680 {lab=VDD,VSS}
N 930 640 950 640 {lab=D}
N 930 660 950 660 {lab=L1}
N 1030 650 1050 650 {lab=E}
N 1230 670 1250 670 {lab=CN}
N 1230 650 1250 650 {lab=CP}
N 1160 680 1170 680 {lab=VDD,VSS}
N 1150 660 1170 660 {lab=CLK}
N 1150 640 1170 640 {lab=E}
C {custom_devs/lab_pin2.sym} 240 90 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 120 0 1 {\{name=g2 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 90 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 150 0 1 {\{name=g4 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 130 0 0 {\{name=g5 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 180 0 1 {\{name=g9 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 510 0 0 {\{name=g10 lab=SN pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 570 0 0 {\{name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 550 0 0 {\{name=g12 lab=CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 570 0 0 {\{name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 550 0 0 {\{name=g14 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 530 0 0 {\{name=g15 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 530 0 0 {\{name=g16 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 510 0 0 {\{name=g17 lab=SN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1060 490 0 0 {\{name=g18 lab=L0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 490 0 0 {\{name=g19 lab=D pinnumber=1}
C {custom_devs/lab1_wire.sym} 1255 490 0 0 {\{name=g20 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1300 510 0 0 {\{name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1390 480 0 1 {\{name=g22 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1390 500 0 1 {\{name=g23 lab=QN pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 210 120 0 0 {\{name=g30 lab=D pinnumber=0}
C {devices/ipin.sym} 210 90 0 0 {\{name=g31 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 2030 90 0 0 {\{name=g32 lab=QP pinnumber=1}
C {devices/ipin.sym} 210 150 0 0 {\{name=g33 lab=S pinnumber=0}
C {devices/opin.sym} 2030 130 0 0 {\{name=g34 lab=QN pinnumber=1}
C {devices/ipin.sym} 210 180 0 0 {\{name=g35 lab=CLK pinnumber=0}
C {diglib28/sym/LTCHSN_4X1.sym} 920 460 0 0 {name=LTCH0}
C {diglib28/sym/LTCHSN_4X1.sym} 1120 460 0 0 {name=LTCH1}
C {diglib28/sym/S2DIFF_1X2.sym} 1310 460 0 0 {name=S2D1}
C {custom_devs/lab_pin2.sym} 1160 760 0 0 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 740 0 0 {\{name=g18 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 1260 740 0 1 {\{name=g19 lab=SN pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 1170 710 0 0 {name=INV_4}
C {diglib28/sym/EXOR1_2X1.sym} 950 620 0 0 {name=EXOR}
C {custom_devs/lab_pin2.sym} 940 680 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 640 0 0 {\{name=g28 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 660 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 650 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 670 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 650 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 680 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 660 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 640 0 0 {\{name=g11 lab=E pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1170 630 0 0 {name=S1}
