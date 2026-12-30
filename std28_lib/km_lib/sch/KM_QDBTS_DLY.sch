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
N 930 400 950 400 {lab=VSS}
N 930 380 950 380 {lab=INIT}
N 940 440 950 440 {lab=VDD,VSS}
N 930 420 950 420 {lab=CLKB}
N 600 190 620 190 {lab=BTS[17:16]}
N 930 360 950 360 {lab=BTS[17],DA[1:13]}
N 1050 360 1070 360 {lab=DA[1:13],BDLY[17]}
N 1050 380 1070 380 {lab=QRN[1:14]}
N 1050 520 1070 520 {lab=DB[1:13],BDLY[16]}
N 930 520 950 520 {lab=BTS[16],DB[1:13]}
N 930 540 950 540 {lab=INIT}
N 940 600 950 600 {lab=VDD,VSS}
N 930 560 950 560 {lab=VSS}
N 930 580 950 580 {lab=CLKB}
N 1050 540 1070 540 {lab=QQN[1:14]}
N 940 220 950 220 {lab=VDD,VSS}
N 1010 200 1030 200 {lab=CLKB}
N 930 200 950 200 {lab=CLK}
N 590 280 600 280 {lab=BDLY[17:16]}
N 600 160 620 160 {lab=VDD,VSS}
N 600 250 620 250 {lab=CLK}
N 600 220 620 220 {lab=INIT}
C {custom_devs/lab_pin2.sym} 930 400 0 0 {name=g1 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 380 0 0 {name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 440 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 420 0 0 {name=g4 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 190 0 1 {name=g5 lab=BTS[17:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 360 0 0 {name=g6 lab=BTS[17],DA[1:13] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 360 0 1 {name=g7 lab=DA[1:13],BDLY[17] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 380 0 1 {name=g8 lab=QRN[1:14] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 520 0 1 {name=g9 lab=DB[1:13],BDLY[16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 520 0 0 {name=g10 lab=BTS[16],DB[1:13] pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 540 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 600 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 930 560 0 0 {name=g13 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 580 0 0 {name=g14 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1070 540 0 1 {name=g15 lab=QQN[1:14] pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 220 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 200 0 1 {name=g17 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 930 200 0 0 {name=g18 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 280 0 0 {name=g19 lab=BDLY[17:16] pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 160 0 1 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 250 0 1 {name=g21 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 220 0 1 {name=g22 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 600 190 0 0 {name=g23 lab=BTS[17:16] pinnumber=0}
C {diglib28/sym/BUF20_1X1.sym} 950 170 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/opin.sym} 600 280 0 0 {name=g24 lab=BDLY[17:16] pinnumber=1}
C {km_lib/sym/KM_DX_4X2.sym} 950 490 0 0 {name=DX[0:13] spiceprefix=X}
C {km_lib/sym/KM_DX_4X2.sym} 950 330 0 0 {name=DX[14:27] spiceprefix=X}
C {custom_devs/ipin.sym} 600 160 0 0 {name=g25 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 600 250 0 0 {name=g26 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 600 220 0 0 {name=g27 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 630 80 0 0 {name=l1 author="Kenneth Martin"}
