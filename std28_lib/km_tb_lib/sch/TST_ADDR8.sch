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
N 960 550 970 550 {lab=VDD_,VSS}
C {custom_devs/lab_pin2.sym} 960 550 0 0 {name=g1 lab=VDD_,VSS pinnumber=1}
N 950 490 970 490 {lab=A[7:0]}
C {custom_devs/lab1_pin.sym} 950 490 0 0 {name=g2 lab=A[7:0] pinnumber=1}
N 950 510 970 510 {lab=RG_[7:0]}
C {custom_devs/lab1_pin.sym} 950 510 0 0 {name=g3 lab=RG_[7:0] pinnumber=1}
N 950 470 970 470 {lab=VSS}
C {custom_devs/lab_pin2.sym} 950 470 0 0 {name=g4 lab=VSS pinnumber=1}
N 1090 510 1110 510 {lab=S_[7:0]}
C {custom_devs/lab1_pin.sym} 1110 510 0 1 {name=g5 lab=S_[7:0] pinnumber=1}
N 1090 490 1110 490 {lab=P_8}
C {custom_devs/lab1_pin.sym} 1110 490 0 1 {name=g6 lab=P_8 pinnumber=1}
N 1090 470 1110 470 {lab=G_8}
C {custom_devs/lab1_pin.sym} 1110 470 0 1 {name=g7 lab=G_8 pinnumber=1}
N 1090 530 1110 530 {lab=C_8}
C {custom_devs/lab1_pin.sym} 1110 530 0 1 {name=g8 lab=C_8 pinnumber=1}
N 900 850 920 850 {lab=D0_[7:0]}
C {custom_devs/lab1_pin.sym} 900 850 0 0 {name=g9 lab=D0_[7:0] pinnumber=1}
N 1060 870 1080 870 {lab=RGN_[7:0]}
C {custom_devs/lab1_pin.sym} 1080 870 0 1 {name=g10 lab=RGN_[7:0] pinnumber=1}
N 1060 850 1080 850 {lab=RG_[7:0]}
C {custom_devs/lab1_pin.sym} 1080 850 0 1 {name=g11 lab=RG_[7:0] pinnumber=1}
N 910 910 920 910 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 910 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
N 900 870 920 870 {lab=INIT}
C {custom_devs/lab1_pin.sym} 900 870 0 0 {name=g13 lab=INIT pinnumber=1}
N 900 830 920 830 {lab=S_[7:0]}
C {custom_devs/lab1_pin.sym} 900 830 0 0 {name=g14 lab=S_[7:0] pinnumber=1}
N 650 890 670 890 {lab=CLK}
C {custom_devs/lab1_pin.sym} 650 890 0 0 {name=g15 lab=CLK pinnumber=1}
N 660 910 670 910 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 660 910 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 730 890 920 890 {lab=CLKB}
C {custom_devs/lab1_wire.sym} 825 890 0 0 {name=g17 lab=CLKB pinnumber=1}
N 660 550 680 550 {lab=VDD}
C {custom_devs/lab_pin2.sym} 660 550 0 0 {name=g18 lab=VDD pinnumber=1}
N 760 550 780 550 {lab=VDD_}
C {custom_devs/lab_pin2.sym} 780 550 0 1 {name=g19 lab=VDD_ pinnumber=1}
N 1320 510 1340 510 {lab=RG_[7:0]}
C {custom_devs/lab1_pin.sym} 1320 510 0 0 {name=g20 lab=RG_[7:0] pinnumber=1}
N 1320 530 1340 530 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1320 530 0 0 {name=g21 lab=CLKB pinnumber=1}
N 1330 550 1340 550 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1330 550 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
N 1480 530 1500 530 {lab=DAT[7:0]}
C {custom_devs/lab1_pin.sym} 1500 530 0 1 {name=g23 lab=DAT[7:0] pinnumber=1}
C {km_lib/sym/CLA8.sym} 970 440 0 0 {name=CLA8 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 670 860 0 0 {name=BUF_0 spiceprefix=X}
C {spice/sym/RES.sym} 680 530 0 0 {name=RVDD format="@spiceprefix@name @pinlist @VALUE" VALUE=1M TC1='-3.5E-4*1.0' GNOISE=0.0}
C {km_lib/sym/OUT_BUS8.sym} 1340 480 0 0 {name=RL_BS spiceprefix=X}
C {km_lib/sym/KM_REG8B.sym} 920 800 0 0 {name=REG spiceprefix=X}
C {custom_devs/ipin.sym} 420 450 0 0 {name=p1 lab=A[7:0] pinnumber=0}
C {custom_devs/ipin.sym} 420 480 0 0 {name=p2 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 420 510 0 0 {name=p3 lab=D0_[7:0] pinnumber=0}
C {custom_devs/ipin.sym} 420 540 0 0 {name=p4 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 420 570 0 0 {name=p5 lab=VDD_ pinnumber=0}
C {custom_devs/opin.sym} 420 630 0 0 {name=p6 lab=C_8 pinnumber=1}
C {custom_devs/opin.sym} 420 660 0 0 {name=p7 lab=DAT[7:0] pinnumber=1}
C {custom_devs/opin.sym} 420 690 0 0 {name=p8 lab=G_8 pinnumber=1}
C {custom_devs/opin.sym} 420 720 0 0 {name=p9 lab=P_8 pinnumber=1}
C {custom_devs/opin.sym} 420 750 0 0 {name=p10 lab=RGN_[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 420 600 0 0 {name=p11 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 480 370 0 0 {name=l1 author="Kenneth Martin"}
