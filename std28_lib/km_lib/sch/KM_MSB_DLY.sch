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
N 930 440 950 440 {lab=VSS}
C {custom_devs/lab_pin2.sym} 930 440 0 0 {name=g1 lab=VSS pinnumber=1}
N 930 420 950 420 {lab=INIT}
C {custom_devs/lab1_pin.sym} 930 420 0 0 {name=g2 lab=INIT pinnumber=1}
N 940 480 950 480 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 480 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 930 460 950 460 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 930 460 0 0 {name=g4 lab=CLKB pinnumber=1}
N 620 310 640 310 {lab=RDLY17}
C {custom_devs/lab1_pin.sym} 620 310 0 0 {name=g5 lab=RDLY17 pinnumber=1}
N 640 190 660 190 {lab=RL17}
C {custom_devs/lab1_pin.sym} 660 190 0 1 {name=g6 lab=RL17 pinnumber=1}
N 640 220 660 220 {lab=QD17}
C {custom_devs/lab1_pin.sym} 660 220 0 1 {name=g7 lab=QD17 pinnumber=1}
N 620 340 640 340 {lab=QDLY17}
C {custom_devs/lab1_pin.sym} 620 340 0 0 {name=g8 lab=QDLY17 pinnumber=1}
N 930 400 950 400 {lab=RL17,DR[1:12]}
C {custom_devs/lab1_pin.sym} 930 400 0 0 {name=g9 lab=RL17,DR[1:12] pinnumber=1}
N 1050 400 1070 400 {lab=DR[1:12],RDLY17}
C {custom_devs/lab1_pin.sym} 1070 400 0 1 {name=g10 lab=DR[1:12],RDLY17 pinnumber=1}
N 1050 420 1070 420 {lab=QRN[1:13]}
C {custom_devs/lab1_pin.sym} 1070 420 0 1 {name=g11 lab=QRN[1:13] pinnumber=1}
N 1050 560 1070 560 {lab=DQ[1:12],QDLY17}
C {custom_devs/lab1_pin.sym} 1070 560 0 1 {name=g12 lab=DQ[1:12],QDLY17 pinnumber=1}
N 930 560 950 560 {lab=QD17,DQ[1:12]}
C {custom_devs/lab1_pin.sym} 930 560 0 0 {name=g13 lab=QD17,DQ[1:12] pinnumber=1}
N 930 580 950 580 {lab=INIT}
C {custom_devs/lab1_pin.sym} 930 580 0 0 {name=g14 lab=INIT pinnumber=1}
N 940 640 950 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 640 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 930 600 950 600 {lab=VSS}
C {custom_devs/lab_pin2.sym} 930 600 0 0 {name=g16 lab=VSS pinnumber=1}
N 930 620 950 620 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 930 620 0 0 {name=g17 lab=CLKB pinnumber=1}
N 1050 580 1070 580 {lab=QQN[1:13]}
C {custom_devs/lab1_pin.sym} 1070 580 0 1 {name=g18 lab=QQN[1:13] pinnumber=1}
N 940 220 950 220 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 220 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 1010 200 1030 200 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1030 200 0 1 {name=g20 lab=CLKB pinnumber=1}
N 930 200 950 200 {lab=CLK}
C {custom_devs/lab1_pin.sym} 930 200 0 0 {name=g21 lab=CLK pinnumber=1}
N 640 160 660 160 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 660 160 0 1 {name=g22 lab=VDD,VSS pinnumber=1}
N 640 280 660 280 {lab=CLK}
C {custom_devs/lab1_pin.sym} 660 280 0 1 {name=g23 lab=CLK pinnumber=1}
N 640 250 660 250 {lab=INIT}
C {custom_devs/lab1_pin.sym} 660 250 0 1 {name=g24 lab=INIT pinnumber=1}
C {custom_devs/opin.sym} 640 310 0 0 {name=g25 lab=RDLY17 pinnumber=1}
C {custom_devs/ipin.sym} 640 190 0 0 {name=g26 lab=RL17 pinnumber=0}
C {custom_devs/ipin.sym} 640 220 0 0 {name=g27 lab=QD17 pinnumber=0}
C {custom_devs/opin.sym} 640 340 0 0 {name=g28 lab=QDLY17 pinnumber=1}
C {km_lib/sym/KM_DX_4X2.sym} 950 530 0 0 {name=DX[1:13] spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 950 370 0 0 {name=DX_2[1:13] spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 950 170 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 640 160 0 0 {name=g29 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 640 280 0 0 {name=g30 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 640 250 0 0 {name=g31 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 710 80 0 0 {name=l1 author="Kenneth Martin"}
