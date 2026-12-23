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
N 490 960 510 960 {lab=VDD,VSS}
N 510 760 530 760 {lab=LD}
N 490 890 510 890 {lab=QP[19:0]}
N 510 850 530 850 {lab=CLK}
N 490 920 510 920 {lab=QN[19:0]}
N 510 820 530 820 {lab=INIT}
N 510 790 530 790 {lab=D[19:0]}
N 880 790 890 790 {lab=D[19:0]}
N 880 810 890 810 {lab=INIT}
N 880 850 890 850 {lab=VDD,VSS}
N 970 770 990 770 {lab=QP[19:0]}
N 970 790 990 790 {lab=QN[19:0]}
N 700 850 710 850 {lab=VDD,VSS}
N 690 830 710 830 {lab=CLK}
N 770 830 890 830 {lab=CLKBF}
N 700 770 710 770 {lab=VDD,VSS}
N 690 750 710 750 {lab=LD}
N 770 750 840 750 {lab=LDBF}
N 840 750 840 770 {lab=LDBF}
N 840 770 890 770 {lab=LDBF}
C {custom_devs/lab1_pin.sym} 530 760 0 1 {name=g4 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 890 0 0 {name=g5 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 850 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 920 0 0 {name=g7 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 820 0 1 {name=g8 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 790 0 1 {name=g11 lab=D[19:0] pinnumber=1}
C {custom_devs/title.sym} 550 650 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 490 960 0 0 {name=g17 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 510 760 0 0 {name=g18 lab=LD pinnumber=0}
C {custom_devs/opin.sym} 510 890 0 0 {name=g19 lab=QP[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 510 850 0 0 {name=g20 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 510 920 0 0 {name=g21 lab=QN[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 510 820 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 510 790 0 0 {name=g23 lab=D[19:0] pinnumber=0}
C {cstmdig28/sym/LER_4X2.sym} 890 740 0 0 {name=LR[19:0] circuit=sync}
C {custom_devs/lab1_pin.sym} 880 790 0 0 {name=g24 lab=D[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 810 0 0 {name=g25 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 770 0 1 {name=g29 lab=QP[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 790 0 1 {name=g30 lab=QN[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 690 830 0 0 {name=g31 lab=CLK pinnumber=1}
C {custom_devs/lab1_wire.sym} 830 830 0 0 {name=g32 lab=CLKBF pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 710 800 0 0 {name=CKBFR1 spiceprefix=X}
C {custom_devs/lab_wire3.sym} 880 850 2 1 {name=l2 sig_type=std_logic lab=VDD,VSS}
C {custom_devs/lab_wire3.sym} 700 850 2 1 {name=l3 sig_type=std_logic lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 510 960 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 690 750 0 0 {name=g2 lab=LD pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 710 720 0 0 {name=CKBFR2 spiceprefix=X}
C {custom_devs/lab_wire3.sym} 700 770 2 1 {name=l4 sig_type=std_logic lab=VDD,VSS}
C {custom_devs/lab1_wire.sym} 840 750 0 0 {name=g3 lab=LDBF pinnumber=1}
