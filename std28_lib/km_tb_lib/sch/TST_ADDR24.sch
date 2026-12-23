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
N 950 490 970 490 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 950 490 0 0 {name=g2 lab=A[23:0] pinnumber=1}
N 950 510 970 510 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 950 510 0 0 {name=g3 lab=RG_[23:0] pinnumber=1}
N 950 470 970 470 {lab=VSS}
C {custom_devs/lab_pin2.sym} 950 470 0 0 {name=g4 lab=VSS pinnumber=1}
N 1110 510 1130 510 {lab=S_[23:0]}
C {custom_devs/lab1_pin.sym} 1130 510 0 1 {name=g5 lab=S_[23:0] pinnumber=1}
N 1110 490 1130 490 {lab=P_34}
C {custom_devs/lab1_pin.sym} 1130 490 0 1 {name=g6 lab=P_34 pinnumber=1}
N 1110 470 1130 470 {lab=G_24}
C {custom_devs/lab1_pin.sym} 1130 470 0 1 {name=g7 lab=G_24 pinnumber=1}
N 1110 530 1130 530 {lab=C_24}
C {custom_devs/lab1_pin.sym} 1130 530 0 1 {name=g8 lab=C_24 pinnumber=1}
N 900 880 920 880 {lab=D0_[23:0]}
C {custom_devs/lab1_pin.sym} 900 880 0 0 {name=g9 lab=D0_[23:0] pinnumber=1}
N 1080 900 1100 900 {lab=RGN_[23:0]}
C {custom_devs/lab1_pin.sym} 1100 900 0 1 {name=g10 lab=RGN_[23:0] pinnumber=1}
N 1080 880 1100 880 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 1100 880 0 1 {name=g11 lab=RG_[23:0] pinnumber=1}
N 910 940 920 940 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 940 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
N 900 900 920 900 {lab=INIT}
C {custom_devs/lab1_pin.sym} 900 900 0 0 {name=g13 lab=INIT pinnumber=1}
N 900 860 920 860 {lab=S_[23:0]}
C {custom_devs/lab1_pin.sym} 900 860 0 0 {name=g14 lab=S_[23:0] pinnumber=1}
N 650 920 670 920 {lab=CLK}
C {custom_devs/lab1_pin.sym} 650 920 0 0 {name=g15 lab=CLK pinnumber=1}
N 660 940 670 940 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 660 940 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 730 920 920 920 {lab=CLKB}
C {custom_devs/lab1_wire.sym} 825 920 0 0 {name=g17 lab=CLKB pinnumber=1}
N 660 550 680 550 {lab=VDD}
C {custom_devs/lab_pin2.sym} 660 550 0 0 {name=g18 lab=VDD pinnumber=1}
N 760 550 780 550 {lab=VDD_}
C {custom_devs/lab_pin2.sym} 780 550 0 1 {name=g19 lab=VDD_ pinnumber=1}
N 1380 490 1400 490 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 1380 490 0 0 {name=g20 lab=RG_[23:0] pinnumber=1}
N 1380 510 1400 510 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1380 510 0 0 {name=g21 lab=CLKB pinnumber=1}
N 1390 530 1400 530 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1390 530 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
N 1540 510 1560 510 {lab=DAT[23:0]}
C {custom_devs/lab1_pin.sym} 1560 510 0 1 {name=g23 lab=DAT[23:0] pinnumber=1}
N 930 670 950 670 {lab=S_[23:0]}
C {custom_devs/lab1_pin.sym} 930 670 0 0 {name=g24 lab=S_[23:0] pinnumber=1}
N 930 690 950 690 {lab=INIT}
C {custom_devs/lab1_pin.sym} 930 690 0 0 {name=g25 lab=INIT pinnumber=1}
N 930 710 950 710 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 930 710 0 0 {name=g26 lab=CLKB pinnumber=1}
N 940 730 950 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 730 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
N 1090 670 1110 670 {lab=RG24_[23:0]}
C {custom_devs/lab1_pin.sym} 1110 670 0 1 {name=g28 lab=RG24_[23:0] pinnumber=1}
C {km_lib/sym/CLA24.sym} 970 440 0 0 {name=CLA24 spiceprefix=X}
C {km_lib/sym/KM_REGS24.sym} 920 830 0 0 {name=REG spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 670 890 0 0 {name=BUF[0:1] spiceprefix=X}
C {spice/sym/RES.sym} 680 530 0 0 {name=RVDD format="@spiceprefix@name @pinlist @VALUE" VALUE=1M TC1='-3.5E-4*1.0' GNOISE=0.0}
C {km_lib/sym/OUT_BUS24.sym} 1400 460 0 0 {name=RL_BS spiceprefix=X}
C {km_lib/sym/KM_RG24.sym} 950 640 0 0 {name=RG24 spiceprefix=X}
C {custom_devs/ipin.sym} 400 450 0 0 {name=p1 lab=A[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 400 480 0 0 {name=p2 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 400 510 0 0 {name=p3 lab=D0_[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 400 540 0 0 {name=p4 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 400 570 0 0 {name=p5 lab=VDD_ pinnumber=0}
C {custom_devs/opin.sym} 400 630 0 0 {name=p6 lab=C_24 pinnumber=1}
C {custom_devs/opin.sym} 400 660 0 0 {name=p7 lab=DAT[23:0] pinnumber=1}
C {custom_devs/opin.sym} 400 690 0 0 {name=p8 lab=G_24 pinnumber=1}
C {custom_devs/opin.sym} 400 720 0 0 {name=p9 lab=P_34 pinnumber=1}
C {custom_devs/opin.sym} 400 750 0 0 {name=p10 lab=RG24_[23:0] pinnumber=1}
C {custom_devs/opin.sym} 400 780 0 0 {name=p11 lab=RGN_[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 400 600 0 0 {name=p12 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 450 370 0 0 {name=l1 author="Kenneth Martin"}
