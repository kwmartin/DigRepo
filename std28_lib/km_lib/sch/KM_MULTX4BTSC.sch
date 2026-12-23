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
N 210 190 230 190 {lab=VDD,VSS}
N 210 220 230 220 {lab=IN[19:0]}
N 210 250 230 250 {lab=K[3:0]}
N 190 340 210 340 {lab=OUT[23:0]}
N 900 460 910 460 {lab=VDD,VSS}
N 890 420 910 420 {lab=VSS,VSS,VSS,VSS,IN[19:0]}
N 890 440 910 440 {lab=K[0]}
N 1050 420 1480 420 {lab=N0_[23:0]}
N 890 530 910 530 {lab=K[1]}
N 890 510 910 510 {lab=VSS,VSS,VSS,IN[19:0],VSS}
N 900 550 910 550 {lab=VDD,VSS}
N 1380 440 1480 440 {lab=N1_[23:0]}
N 1380 440 1380 510 {lab=N1_[23:0]}
N 1050 510 1380 510 {lab=N1_[23:0]}
N 890 710 910 710 {lab=K[3]}
N 890 690 910 690 {lab=VSS,IN[19:0],VSS,VSS,VSS}
N 900 730 910 730 {lab=VDD,VSS}
N 890 620 910 620 {lab=K[2]}
N 890 600 910 600 {lab=VSS,VSS,IN[19:0],VSS,VSS}
N 900 640 910 640 {lab=VDD,VSS}
N 1430 460 1480 460 {lab=N2_[23:0]}
N 1430 460 1430 600 {lab=N2_[23:0]}
N 1050 600 1430 600 {lab=N2_[23:0]}
N 1050 690 1070 690 {lab=N3_[23:0]}
N 1310 830 1330 830 {lab=P1}
N 1310 810 1330 810 {lab=G1}
N 1310 870 1330 870 {lab=C1}
N 1160 890 1170 890 {lab=VDD,VSS}
N 1150 810 1170 810 {lab=VSS}
N 1150 830 1170 830 {lab=SM1_[23:0]}
N 1150 850 1170 850 {lab=CR1_[23:0]}
N 1310 850 1750 850 {lab=S1_[23:0]}
N 210 280 230 280 {lab=INIT}
N 210 310 230 310 {lab=CLK}
N 1730 890 1750 890 {lab=CLK1}
N 1890 850 1910 850 {lab=OUT[23:0]}
N 1740 910 1750 910 {lab=VDD,VSS}
N 1730 870 1750 870 {lab=INIT}
N 1140 250 1150 250 {lab=VDD,VSS}
N 1130 230 1150 230 {lab=CLK}
N 1210 230 1230 230 {lab=CLK1}
N 1470 480 1480 480 {lab=VDD,VSS}
N 1640 440 1660 440 {lab=SM0_[24:0]}
N 1640 460 1660 460 {lab=CR0_[24:0]}
N 660 850 680 850 {lab=CR1_[24:0]}
N 490 870 500 870 {lab=VDD,VSS}
N 660 830 680 830 {lab=SM1_[24:0]}
N 480 810 500 810 {lab=SM0_[23:0]}
N 480 830 500 830 {lab=CR0_[23:0]}
N 480 850 500 850 {lab=N3_[23:0]}
N 1470 480 1470 500 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 230 190 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g2 lab=IN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g3 lab=K[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 340 0 0 {name=g4 lab=OUT[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 460 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 420 0 0 {name=g6 lab=VSS,VSS,VSS,VSS,IN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 440 0 0 {name=g7 lab=K[0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1265 420 0 0 {name=g8 lab=N0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 530 0 0 {name=g9 lab=K[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 510 0 0 {name=g10 lab=VSS,VSS,VSS,IN[19:0],VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 550 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 1385 440 0 0 {name=g12 lab=N1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 710 0 0 {name=g13 lab=K[3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 690 0 0 {name=g14 lab=VSS,IN[19:0],VSS,VSS,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 730 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 620 0 0 {name=g16 lab=K[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 600 0 0 {name=g17 lab=VSS,VSS,IN[19:0],VSS,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 640 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1430 530 0 1 {name=g19 lab=N2_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 690 0 1 {name=g20 lab=N3_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1330 830 0 1 {name=g21 lab=P1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1330 810 0 1 {name=g22 lab=G1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1330 870 0 1 {name=g23 lab=C1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 890 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1150 810 0 0 {name=g25 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 830 0 0 {name=g26 lab=SM1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 850 0 0 {name=g27 lab=CR1_[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1530 850 0 0 {name=g28 lab=S1_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 280 0 1 {name=g29 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 310 0 1 {name=g30 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1730 890 0 0 {name=g31 lab=CLK1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1910 850 0 1 {name=g32 lab=OUT[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1740 910 0 0 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1730 870 0 0 {name=g34 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 250 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 230 0 0 {name=g36 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1230 230 0 1 {name=g37 lab=CLK1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1470 500 0 1 {name=g38 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1660 440 0 1 {name=g39 lab=SM0_[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1660 460 0 1 {name=g40 lab=CR0_[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 850 0 1 {name=g41 lab=CR1_[24:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 490 870 0 0 {name=g42 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 830 0 1 {name=g43 lab=SM1_[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 810 0 0 {name=g44 lab=SM0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 830 0 0 {name=g45 lab=CR0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 850 0 0 {name=g46 lab=N3_[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g47 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g48 lab=IN[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g49 lab=K[3:0] pinnumber=0}
C {custom_devs/opin.sym} 210 340 0 0 {name=g50 lab=OUT[23:0] pinnumber=1}
C {km_lib/sym/KM_INGAT.sym} 910 390 0 0 {name=GT0 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 910 480 0 0 {name=GT1 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 910 660 0 0 {name=GT3 spiceprefix=X}
C {km_lib/sym/KM_INGAT.sym} 910 570 0 0 {name=GT2 spiceprefix=X}
C {km_lib/sym/CLA24.sym} 1170 780 0 0 {name=CGP1 spiceprefix=X}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g51 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g52 lab=CLK pinnumber=0}
C {km_lib/sym/KM_RG24.sym} 1750 820 0 0 {name=REG2 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 1150 200 0 0 {name=BUF[0:1] spiceprefix=X}
C {km_lib/sym/CSA24_A3.sym} 1480 390 0 0 {name=CSADDR0 spiceprefix=X}
C {km_lib/sym/CSA24_A3.sym} 500 780 0 0 {name=CSADDR1 spiceprefix=X}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
