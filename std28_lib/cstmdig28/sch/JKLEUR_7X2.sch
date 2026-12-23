v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 850 505 850 530 {lab=U}
N 820 600 830 600 {lab=VDD,VSS}
N 570 520 590 520 {lab=L}
N 570 560 590 560 {lab=J}
N 570 580 590 580 {lab=K}
N 1550 590 1560 590 {lab=VDD,VSS}
N 580 640 590 640 {lab=VDD,VSS}
N 1620 560 1690 560 {lab=QN}
N 570 540 590 540 {lab=LI}
N 770 580 830 580 {lab=QP}
N 770 580 770 740 {lab=QP}
N 540 740 770 740 {lab=QP}
N 540 600 590 600 {lab=QP}
N 540 600 540 740 {lab=QP}
N 770 740 1650 740 {lab=QP}
N 1650 580 1650 740 {lab=QP}
N 1620 580 1650 580 {lab=QP}
N 1650 580 1690 580 {lab=QP}
N 710 560 830 560 {lab=JKMX}
N 1170 570 1370 570 {lab=L0}
N 900 570 1090 570 {lab=MX2}
N 1070 590 1090 590 {lab=SN}
N 1080 650 1090 650 {lab=VDD,VSS}
N 1070 610 1090 610 {lab=CP}
N 1070 630 1090 630 {lab=CN}
N 1350 630 1370 630 {lab=CP}
N 1360 650 1370 650 {lab=VDD,VSS}
N 1350 590 1370 590 {lab=SN}
N 1350 610 1370 610 {lab=CN}
N 1060 880 1080 880 {lab=R}
N 1070 900 1080 900 {lab=VDD,VSS}
N 240 100 270 100 {lab=VDD,VSS}
N 240 130 260 130 {lab=U}
N 240 160 260 160 {lab=L}
N 240 190 260 190 {lab=LI}
N 240 220 260 220 {lab=J}
N 240 250 260 250 {lab=K}
N 240 280 260 280 {lab=R}
N 240 310 260 310 {lab=CLK}
N 1990 130 2020 130 {lab=QN}
N 1990 100 2020 100 {lab=QP}
N 560 620 590 620 {lab=L1}
N 560 620 560 710 {lab=L1}
N 560 710 1510 710 {lab=L1}
N 1510 570 1510 710 {lab=L1}
N 1510 570 1560 570 {lab=L1}
N 1450 570 1510 570 {lab=L1}
N 1140 810 1160 810 {lab=CN}
N 1140 790 1160 790 {lab=CP}
N 1070 820 1080 820 {lab=VDD,VSS}
N 1060 800 1080 800 {lab=CLK}
N 1140 880 1160 880 {lab=SN}
C {custom_devs/lab1_pin.sym} 850 505 0 1 {\{name=g1 lab=U pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 600 0 0 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 520 0 0 {\{name=g3 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 560 0 0 {\{name=g4 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 580 0 0 {\{name=g5 lab=K pinnumber=1}
C {custom_devs/lab_pin2.sym} 1550 590 0 0 {\{name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 580 640 0 0 {\{name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1690 560 0 1 {\{name=g8 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 540 0 0 {\{name=g9 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 1690 580 0 1 {\{name=g10 lab=QP pinnumber=1}
C {custom_devs/lab1_wire.sym} 770 560 0 0 {\{name=g11 lab=JKMX pinnumber=1}
C {custom_devs/lab1_wire.sym} 1270 570 0 0 {\{name=g12 lab=L0 pinnumber=1}
C {custom_devs/lab1_wire.sym} 995 570 0 0 {\{name=g13 lab=MX2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 590 0 0 {\{name=g14 lab=SN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1080 650 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 610 0 0 {\{name=g16 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 630 0 0 {\{name=g17 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 630 0 0 {\{name=g18 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1360 650 0 0 {\{name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 590 0 0 {\{name=g20 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 610 0 0 {\{name=g21 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 880 0 0 {\{name=g27 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 900 0 0 {\{name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 880 0 1 {\{name=g29 lab=SN pinnumber=1}
C {custom_devs/lab_pin2.sym} 270 100 0 1 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 130 0 1 {\{name=g31 lab=U pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 160 0 1 {\{name=g32 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 190 0 1 {\{name=g33 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 220 0 1 {\{name=g34 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 250 0 1 {\{name=g35 lab=K pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 280 0 1 {\{name=g36 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 310 0 1 {\{name=g37 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1990 130 0 0 {\{name=g38 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1990 100 0 0 {\{name=g39 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 665 0 1 {\{name=g40 lab=L1 pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 1560 540 0 0 {name=S2D}
C {diglib28/sym/MXN1_3X1.sym} 830 530 0 0 {name=MXN MODEL=DG_MXN2_3X1}
C {cstmdig28/sym/JK_MX_6X1.sym} 590 490 0 0 {name=JK_MX}
C {diglib28/sym/LTCHSN_4X1.sym} 1090 540 0 0 {name=LTCH0}
C {diglib28/sym/LTCHSN_4X1.sym} 1370 540 0 0 {name=LTCH1}
C {diglib28/sym/INV2_1X1.sym} 1080 850 0 0 {name=INV_2}
C {custom_devs/ipin.sym} 240 100 0 0 {\{name=g41 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 240 130 0 0 {\{name=g42 lab=U pinnumber=0}
C {custom_devs/ipin.sym} 240 160 0 0 {\{name=g43 lab=L pinnumber=0}
C {custom_devs/ipin.sym} 240 190 0 0 {\{name=g44 lab=LI pinnumber=0}
C {custom_devs/ipin.sym} 240 220 0 0 {\{name=g45 lab=J pinnumber=0}
C {custom_devs/ipin.sym} 240 250 0 0 {\{name=g46 lab=K pinnumber=0}
C {custom_devs/ipin.sym} 240 280 0 0 {\{name=g47 lab=R pinnumber=0}
C {custom_devs/ipin.sym} 240 310 0 0 {\{name=g48 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 2020 100 0 0 {\{name=g49 lab=QP pinnumber=1}
C {custom_devs/opin.sym} 2020 130 0 0 {\{name=g50 lab=QN pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 1160 810 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 790 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 820 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 1080 770 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 1060 800 0 0 {\{name=g11 lab=CLK pinnumber=1}
N 840 780 860 780 {lab=MX2}
N 840 800 860 800 {lab=L1}
N 850 820 860 820 {lab=VDD,VSS}
N 940 790 960 790 {lab=E}
N 1060 780 1080 780 {lab=E}
C {diglib28/sym/EXOR1_2X1.sym} 860 760 0 0 {name=EXOR}
C {custom_devs/lab1_pin.sym} 840 780 0 0 {\{name=g301 lab=MX2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 800 0 0 {\{name=g302 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 820 0 0 {\{name=g303 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 790 0 1 {\{name=g304 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 780 0 0 {\{name=g305 lab=E pinnumber=1}
