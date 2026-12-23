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
N 700 610 720 610 {lab=VDD,VSS}
N 700 640 720 640 {lab=D}
N 680 730 700 730 {lab=QP}
N 700 670 720 670 {lab=R}
N 1070 860 1080 860 {lab=VDD,VSS}
N 960 860 970 860 {lab=VDD,VSS}
N 1050 840 1080 840 {lab=CLN}
N 1030 840 1050 840 {lab=CLN}
N 1050 820 1050 840 {lab=CLN}
N 950 840 970 840 {lab=CLK}
N 1140 840 1160 840 {lab=CLP}
N 700 700 720 700 {lab=CLK}
N 910 710 930 710 {lab=CLN}
N 910 690 930 690 {lab=CLP}
N 920 730 930 730 {lab=VDD,VSS}
N 1090 730 1100 730 {lab=VDD,VSS}
N 1080 690 1100 690 {lab=CLN}
N 1080 710 1100 710 {lab=CLP}
N 910 670 930 670 {lab=RB}
N 1080 670 1100 670 {lab=RB}
N 1010 650 1100 650 {lab=L0}
N 910 650 930 650 {lab=D}
N 1330 650 1350 650 {lab=QP}
N 1260 670 1270 670 {lab=VDD,VSS}
N 1180 650 1270 650 {lab=L1}
N 1070 860 1070 890 {lab=VDD,VSS}
N 1260 670 1260 700 {lab=VDD,VSS}
N 970 980 980 980 {lab=VDD,VSS}
N 960 960 980 960 {lab=R}
N 1040 960 1060 960 {lab=RB}
C {custom_devs/lab_pin2.sym} 720 610 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 640 0 1 {name=g2 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 730 0 0 {name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 670 0 1 {name=g4 lab=R pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 890 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 860 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 820 0 1 {name=g7 lab=CLN pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 840 0 0 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 840 0 1 {name=g9 lab=CLP pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 700 0 1 {name=g10 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 710 0 0 {name=g11 lab=CLN pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 690 0 0 {name=g12 lab=CLP pinnumber=1}
C {custom_devs/lab_pin2.sym} 920 730 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 730 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 690 0 0 {name=g15 lab=CLN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 710 0 0 {name=g16 lab=CLP pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 670 0 0 {name=g17 lab=RB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 670 0 0 {name=g18 lab=RB pinnumber=1}
C {custom_devs/lab1_wire.sym} 1055 650 0 0 {name=g19 lab=L0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 650 0 0 {name=g20 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 650 0 1 {name=g21 lab=QP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1260 700 0 1 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 1225 650 0 0 {name=g23 lab=L1 pinnumber=1}
C {custom_devs/title.sym} 770 530 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 700 640 0 0 {name=g24 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 700 610 0 0 {name=g25 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 700 730 0 0 {name=g26 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 700 670 0 0 {name=g27 lab=R pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 970 810 0 0 {name=INV1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1080 810 0 0 {name=INV2 spiceprefix=X}
C {custom_devs/ipin.sym} 700 700 0 0 {name=g28 lab=CLK pinnumber=0}
C {diglib28/sym/LTCHR_4X1.sym} 930 620 0 0 {name=L_0 spiceprefix=X}
C {diglib28/sym/LTCHR_4X1.sym} 1100 620 0 0 {name=L_1 spiceprefix=X}
C {diglib28/sym/BUF6_1X1.sym} 1270 620 0 0 {name=BUF1 spiceprefix=X}
C {diglib28/sym/BUF4_1X1.sym} 980 930 0 0 {name=BUF2 spiceprefix=X}
C {custom_devs/lab_pin2.sym} 970 980 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 960 0 0 {name=g30 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 960 0 1 {name=g31 lab=RB pinnumber=1}
