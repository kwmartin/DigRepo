v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 720 470 740 470 {lab=J}
N 720 490 740 490 {lab=K}
N 300 170 330 170 {lab=K}
N 300 110 330 110 {lab=VDD,VSS}
N 300 140 330 140 {lab=J}
N 1900 110 1930 110 {lab=QP}
N 300 200 330 200 {lab=S}
N 1900 140 1930 140 {lab=QN}
N 980 780 990 780 {lab=VDD,VSS}
N 980 760 990 760 {lab=S}
N 960 550 970 550 {lab=VDD,VSS}
N 730 550 740 550 {lab=VDD,VSS}
N 1050 760 1080 760 {lab=SN}
N 950 530 970 530 {lab=CN}
N 950 510 970 510 {lab=CP}
N 950 490 970 490 {lab=SN}
N 820 470 970 470 {lab=JKMXN}
N 1170 550 1180 550 {lab=VDD,VSS}
N 1160 490 1180 490 {lab=SN}
N 1160 510 1180 510 {lab=CN}
N 1160 530 1180 530 {lab=CP}
N 1050 470 1180 470 {lab=N528}
N 650 590 1430 590 {lab=QN}
N 650 530 650 590 {lab=QN}
N 650 530 740 530 {lab=QN}
N 1430 480 1430 590 {lab=QN}
N 1400 480 1430 480 {lab=QN}
N 1430 480 1470 480 {lab=QN}
N 1260 470 1290 470 {lab=L1}
N 610 510 740 510 {lab=L1}
N 610 510 610 620 {lab=L1}
N 610 620 1290 620 {lab=L1}
N 1290 470 1290 620 {lab=L1}
N 1290 470 1340 470 {lab=L1}
N 1330 490 1340 490 {lab=VDD,VSS}
N 1400 460 1470 460 {lab=QP}
N 300 230 330 230 {lab=CLK}
N 990 880 1000 880 {lab=VDD,VSS}
N 980 860 1000 860 {lab=CLK}
N 1060 870 1080 870 {lab=CN}
N 1060 850 1080 850 {lab=CP}
C {custom_devs/lab1_pin.sym} 720 470 0 0 {\{name=g1 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 490 0 0 {\{name=g2 lab=K pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 170 0 1 {\{name=g3 lab=K pinnumber=1}
C {custom_devs/lab_pin2.sym} 330 110 0 1 {\{name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 140 0 1 {\{name=g5 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 110 0 0 {\{name=g6 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 200 0 1 {\{name=g7 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 1900 140 0 0 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 980 780 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 760 0 0 {\{name=g10 lab=S pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 550 0 0 {\{name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 550 0 0 {\{name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 760 0 1 {\{name=g13 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 530 0 0 {\{name=g14 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 510 0 0 {\{name=g15 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 490 0 0 {\{name=g16 lab=SN pinnumber=1}
C {custom_devs/lab1_wire.sym} 895 470 0 0 {\{name=g17 lab=JKMXN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1170 550 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 490 0 0 {\{name=g19 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 510 0 0 {\{name=g20 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 530 0 0 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_wire.sym} 1115 470 0 0 {\{name=g22 lab=N528 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1470 480 0 1 {\{name=g23 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 565 0 1 {\{name=g24 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1330 490 0 0 {\{name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1470 460 0 1 {\{name=g26 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 230 0 1 {\{name=g27 lab=CLK pinnumber=1}
C {diglib28/sym/LTCHSN_4X1.sym} 970 440 0 0 {name=LTCH0}
C {custom_devs/ipin.sym} 300 170 0 0 {\{name=g33 lab=K pinnumber=0}
C {custom_devs/ipin.sym} 300 140 0 0 {\{name=g34 lab=J pinnumber=0}
C {custom_devs/ipin.sym} 300 110 0 0 {\{name=g35 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 1930 110 0 0 {\{name=g36 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 300 200 0 0 {\{name=g37 lab=S pinnumber=0}
C {custom_devs/opin.sym} 1930 140 0 0 {\{name=g38 lab=QN pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 990 730 0 0 {name=INV1}
C {diglib28/sym/LTCHSN_4X1.sym} 1180 440 0 0 {name=LTCH1}
C {diglib28/sym/JKMX_4X1.sym} 740 440 0 0 {name=JKMX}
C {diglib28/sym/S2DIFF_1X2.sym} 1340 440 0 0 {name=S2D}
C {custom_devs/ipin.sym} 300 230 0 0 {\{name=g39 lab=CLK pinnumber=0}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 990 880 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 1000 830 0 0 {name=S2D2}
C {custom_devs/lab1_pin.sym} 980 860 0 0 {\{name=g28 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 850 0 1 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 870 0 1 {\{name=g24 lab=CN pinnumber=1}
