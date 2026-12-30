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
N 210 150 240 150 {lab=R}
N 2000 130 2030 130 {lab=QN}
N 210 180 240 180 {lab=CLK}
N 1100 510 1120 510 {lab=RN}
N 910 570 920 570 {lab=VDD,VSS}
N 900 550 920 550 {lab=CN}
N 1110 570 1120 570 {lab=VDD,VSS}
N 1100 550 1120 550 {lab=CP}
N 1100 530 1120 530 {lab=CN}
N 900 530 920 530 {lab=CP}
N 900 510 920 510 {lab=RN}
N 1000 490 1120 490 {lab=L0}
N 820 490 920 490 {lab=DN}
N 1200 490 1280 490 {lab=L1}
N 750 510 760 510 {lab=VDD,VSS}
N 740 490 760 490 {lab=D}
N 1270 510 1280 510 {lab=VDD,VSS}
N 1340 480 1410 480 {lab=QN}
N 1340 500 1410 500 {lab=QP}
N 1110 770 1120 770 {lab=VDD,VSS}
N 1100 750 1120 750 {lab=R}
N 1180 750 1200 750 {lab=RN}
N 890 700 900 700 {lab=VDD,VSS}
N 880 660 900 660 {lab=DN}
N 880 680 900 680 {lab=L1}
N 980 670 1000 670 {lab=E}
N 1180 690 1200 690 {lab=CN}
N 1180 670 1200 670 {lab=CP}
N 1110 700 1120 700 {lab=VDD,VSS}
N 1100 680 1120 680 {lab=CLK}
N 1100 660 1120 660 {lab=E}
C {custom_devs/lab_pin2.sym} 240 90 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 120 0 1 {\{name=g2 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 90 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 150 0 1 {\{name=g4 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 130 0 0 {\{name=g5 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 180 0 1 {\{name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 510 0 0 {\{name=g7 lab=RN pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 570 0 0 {\{name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 550 0 0 {\{name=g9 lab=CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 570 0 0 {\{name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 550 0 0 {\{name=g11 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 530 0 0 {\{name=g12 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 530 0 0 {\{name=g13 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 510 0 0 {\{name=g14 lab=RN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1060 490 0 0 {\{name=g15 lab=L0 pinnumber=1}
C {custom_devs/lab1_wire.sym} 870 490 0 0 {\{name=g16 lab=DN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1240 490 0 0 {\{name=g17 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 510 0 0 {\{name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 490 0 0 {\{name=g22 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 1270 510 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1410 480 0 1 {\{name=g24 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1410 500 0 1 {\{name=g25 lab=QP pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 210 120 0 0 {\{name=g31 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 210 90 0 0 {\{name=g32 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 2030 90 0 0 {\{name=g33 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 210 150 0 0 {\{name=g34 lab=R pinnumber=0}
C {custom_devs/opin.sym} 2030 130 0 0 {\{name=g35 lab=QN pinnumber=1}
C {custom_devs/ipin.sym} 210 180 0 0 {\{name=g36 lab=CLK pinnumber=0}
C {diglib28/sym/LTCHSN_4X1.sym} 920 460 0 0 {name=LTCH0}
C {diglib28/sym/LTCHSN_4X1.sym} 1120 460 0 0 {name=LTCH1}
C {diglib28/sym/S2DIFF_1X2.sym} 1280 460 0 0 {name=S1}
C {diglib28/sym/INV2_1X1.sym} 760 460 0 0 {name=INV0}
C {custom_devs/lab1_pin.sym} 1200 750 0 1 {\{name=g28 lab=RN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 750 0 0 {\{name=g29 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 770 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 1120 720 0 0 {name=RINV}
C {diglib28/sym/EXOR1_2X1.sym} 900 640 0 0 {name=EXOR}
C {custom_devs/lab_pin2.sym} 890 700 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 660 0 0 {\{name=g28 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 680 0 0 {\{name=g28 lab=L1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 670 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1200 690 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1200 670 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 700 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 680 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 660 0 0 {\{name=g11 lab=E pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1120 650 0 0 {name=S2}
