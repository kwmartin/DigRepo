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
N 950 490 970 490 {lab=A[19:0]}
C {custom_devs/lab1_pin.sym} 950 490 0 0 {name=g2 lab=A[19:0] pinnumber=1}
N 950 510 970 510 {lab=RG_[19:0]}
C {custom_devs/lab1_pin.sym} 950 510 0 0 {name=g3 lab=RG_[19:0] pinnumber=1}
N 950 470 970 470 {lab=VSS}
C {custom_devs/lab_pin2.sym} 950 470 0 0 {name=g4 lab=VSS pinnumber=1}
N 1110 510 1130 510 {lab=S_[19:0]}
C {custom_devs/lab1_pin.sym} 1130 510 0 1 {name=g5 lab=S_[19:0] pinnumber=1}
N 1110 490 1130 490 {lab=P_19}
C {custom_devs/lab1_pin.sym} 1130 490 0 1 {name=g6 lab=P_19 pinnumber=1}
N 1110 470 1130 470 {lab=G_19}
C {custom_devs/lab1_pin.sym} 1130 470 0 1 {name=g7 lab=G_19 pinnumber=1}
N 1110 530 1130 530 {lab=C_19}
C {custom_devs/lab1_pin.sym} 1130 530 0 1 {name=g8 lab=C_19 pinnumber=1}
N 620 770 640 770 {lab=CLK}
C {custom_devs/lab1_pin.sym} 620 770 0 0 {name=g9 lab=CLK pinnumber=1}
N 630 790 640 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 630 790 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 700 770 950 770 {lab=CLKB}
C {custom_devs/lab1_wire.sym} 825 770 0 0 {name=g11 lab=CLKB pinnumber=1}
N 660 550 680 550 {lab=VDD}
C {custom_devs/lab_pin2.sym} 660 550 0 0 {name=g12 lab=VDD pinnumber=1}
N 760 550 780 550 {lab=VDD_}
C {custom_devs/lab_pin2.sym} 780 550 0 1 {name=g13 lab=VDD_ pinnumber=1}
N 1390 510 1410 510 {lab=RG_[19:0]}
C {custom_devs/lab1_pin.sym} 1390 510 0 0 {name=g14 lab=RG_[19:0] pinnumber=1}
N 1390 530 1410 530 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1390 530 0 0 {name=g15 lab=CLKB pinnumber=1}
N 1400 550 1410 550 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1400 550 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 1550 530 1570 530 {lab=DAT[19:0]}
C {custom_devs/lab1_pin.sym} 1570 530 0 1 {name=g17 lab=DAT[19:0] pinnumber=1}
N 930 730 950 730 {lab=D0_[19:0]}
C {custom_devs/lab1_pin.sym} 930 730 0 0 {name=g18 lab=D0_[19:0] pinnumber=1}
N 1110 750 1130 750 {lab=RGN_[19:0]}
C {custom_devs/lab1_pin.sym} 1130 750 0 1 {name=g19 lab=RGN_[19:0] pinnumber=1}
N 930 750 950 750 {lab=INIT}
C {custom_devs/lab1_pin.sym} 930 750 0 0 {name=g20 lab=INIT pinnumber=1}
N 930 710 950 710 {lab=S_[19:0]}
C {custom_devs/lab1_pin.sym} 930 710 0 0 {name=g21 lab=S_[19:0] pinnumber=1}
N 940 790 950 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 790 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
N 1110 730 1130 730 {lab=RG_[19:0]}
C {custom_devs/lab1_pin.sym} 1130 730 0 1 {name=g23 lab=RG_[19:0] pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 640 740 0 0 {name=BUF[0:1] spiceprefix=X}
C {km_lib/sym/CLA20.sym} 970 440 0 0 {name=CLA20 spiceprefix=X}
C {spice/sym/RES.sym} 680 530 0 0 {name=RVDD format="@spiceprefix@name @pinlist @VALUE" VALUE=1M TC1='-3.5E-4*1.0' GNOISE=0.0}
C {km_lib/sym/OUT_BUS20.sym} 1410 480 0 0 {name=RL_BS spiceprefix=X}
C {km_lib/sym/KM_REGS20.sym} 950 680 0 0 {name=REG spiceprefix=X}
C {custom_devs/ipin.sym} 380 450 0 0 {name=p1 lab=A[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 380 480 0 0 {name=p2 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 380 510 0 0 {name=p3 lab=D0_[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 380 540 0 0 {name=p4 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 380 570 0 0 {name=p5 lab=VDD_ pinnumber=0}
C {custom_devs/opin.sym} 380 630 0 0 {name=p6 lab=C_19 pinnumber=1}
C {custom_devs/opin.sym} 380 660 0 0 {name=p7 lab=DAT[19:0] pinnumber=1}
C {custom_devs/opin.sym} 380 690 0 0 {name=p8 lab=G_19 pinnumber=1}
C {custom_devs/opin.sym} 380 720 0 0 {name=p9 lab=P_19 pinnumber=1}
C {custom_devs/opin.sym} 380 750 0 0 {name=p10 lab=RGN_[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 380 600 0 0 {name=p11 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 430 370 0 0 {name=l1 author="Kenneth Martin"}
