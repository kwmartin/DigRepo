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
N 970 870 990 870 {lab=VDD_,VSS}
C {custom_devs/lab_pin2.sym} 970 870 0 0 {name=g1 lab=VDD_,VSS pinnumber=1}
N 970 810 990 810 {lab=K[3:0]}
C {custom_devs/lab1_pin.sym} 970 810 0 0 {name=g2 lab=K[3:0] pinnumber=1}
N 1130 810 1150 810 {lab=OUT[23:0]}
C {custom_devs/lab1_pin.sym} 1150 810 0 1 {name=g3 lab=OUT[23:0] pinnumber=1}
N 720 850 740 850 {lab=CLK}
C {custom_devs/lab1_pin.sym} 720 850 0 0 {name=g4 lab=CLK pinnumber=1}
N 730 870 740 870 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 730 870 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 800 850 990 850 {lab=CLKB}
C {custom_devs/lab1_wire.sym} 895 850 0 0 {name=g6 lab=CLKB pinnumber=1}
N 970 830 990 830 {lab=INIT}
C {custom_devs/lab1_pin.sym} 970 830 0 0 {name=g7 lab=INIT pinnumber=1}
N 990 400 1000 400 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 990 400 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
N 980 360 1000 360 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 980 360 0 0 {name=g9 lab=RG_[23:0] pinnumber=1}
N 980 320 1000 320 {lab=VSS}
C {custom_devs/lab_pin2.sym} 980 320 0 0 {name=g10 lab=VSS pinnumber=1}
N 1140 360 1160 360 {lab=S_[23:0]}
C {custom_devs/lab1_pin.sym} 1160 360 0 1 {name=g11 lab=S_[23:0] pinnumber=1}
N 1140 340 1160 340 {lab=P_32}
C {custom_devs/lab1_pin.sym} 1160 340 0 1 {name=g12 lab=P_32 pinnumber=1}
N 1140 380 1160 380 {lab=C_24}
C {custom_devs/lab1_pin.sym} 1160 380 0 1 {name=g13 lab=C_24 pinnumber=1}
N 1140 320 1160 320 {lab=G_24}
C {custom_devs/lab1_pin.sym} 1160 320 0 1 {name=g14 lab=G_24 pinnumber=1}
N 980 340 1000 340 {lab=IN[23:0]}
C {custom_devs/lab1_pin.sym} 980 340 0 0 {name=g15 lab=IN[23:0] pinnumber=1}
N 970 790 990 790 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 970 790 0 0 {name=g16 lab=RG_[23:0] pinnumber=1}
N 1090 580 1110 580 {lab=RG_[23:0]}
C {custom_devs/lab1_pin.sym} 1110 580 0 1 {name=g17 lab=RG_[23:0] pinnumber=1}
N 1090 600 1110 600 {lab=RGN_[23:0]}
C {custom_devs/lab1_pin.sym} 1110 600 0 1 {name=g18 lab=RGN_[23:0] pinnumber=1}
N 920 640 930 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 920 640 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 910 600 930 600 {lab=INIT}
C {custom_devs/lab1_pin.sym} 910 600 0 0 {name=g20 lab=INIT pinnumber=1}
N 910 560 930 560 {lab=S_[23:0]}
C {custom_devs/lab1_pin.sym} 910 560 0 0 {name=g21 lab=S_[23:0] pinnumber=1}
N 910 620 930 620 {lab=CLK}
C {custom_devs/lab1_pin.sym} 910 620 0 0 {name=g22 lab=CLK pinnumber=1}
N 910 580 930 580 {lab=D0_[23:0]}
C {custom_devs/lab1_pin.sym} 910 580 0 0 {name=g23 lab=D0_[23:0] pinnumber=1}
N 1560 890 1580 890 {lab=DATA_OUT[23:0]}
C {custom_devs/lab1_pin.sym} 1580 890 0 1 {name=g24 lab=DATA_OUT[23:0] pinnumber=1}
N 1400 870 1420 870 {lab=OUT[23:0]}
C {custom_devs/lab1_pin.sym} 1400 870 0 0 {name=g25 lab=OUT[23:0] pinnumber=1}
N 1410 910 1420 910 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1410 910 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
N 1400 890 1420 890 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1400 890 0 0 {name=g27 lab=CLKB pinnumber=1}
N 740 730 760 730 {lab=VDD_}
C {custom_devs/lab_pin2.sym} 760 730 0 1 {name=g28 lab=VDD_ pinnumber=1}
N 640 730 660 730 {lab=VDD}
C {custom_devs/lab_pin2.sym} 640 730 0 0 {name=g29 lab=VDD pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 740 820 0 0 {name=BUF[0:1] spiceprefix=X}
C {km_lib/sym/CLA24.sym} 1000 290 0 0 {name=CLA24 spiceprefix=X}
C {km_lib/sym/KM_REGS24.sym} 930 530 0 0 {name=REG spiceprefix=X}
C {km_lib/sym/KM_MULTX4BTSB.sym} 990 760 0 0 {name=MLT spiceprefix=X}
C {km_lib/sym/OUT_BUS24.sym} 1420 840 0 0 {name=BS24 spiceprefix=X}
C {spice/sym/RES.sym} 660 710 0 0 {name=RVDD format="@spiceprefix@name @pinlist @VALUE" VALUE=1M TC1='-3.5E-4*1.0' GNOISE=0.0}
C {custom_devs/ipin.sym} 390 300 0 0 {name=p1 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 390 330 0 0 {name=p2 lab=D0_[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 390 360 0 0 {name=p3 lab=IN[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 390 390 0 0 {name=p4 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 390 420 0 0 {name=p5 lab=K[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 390 450 0 0 {name=p6 lab=VDD_ pinnumber=0}
C {custom_devs/opin.sym} 390 510 0 0 {name=p7 lab=C_24 pinnumber=1}
C {custom_devs/opin.sym} 390 540 0 0 {name=p8 lab=DATA_OUT[23:0] pinnumber=1}
C {custom_devs/opin.sym} 390 570 0 0 {name=p9 lab=G_24 pinnumber=1}
C {custom_devs/opin.sym} 390 600 0 0 {name=p10 lab=P_32 pinnumber=1}
C {custom_devs/opin.sym} 390 630 0 0 {name=p11 lab=RGN_[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 390 480 0 0 {name=p12 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 440 220 0 0 {name=l1 author="Kenneth Martin"}
