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
N 990 150 1010 150 {lab=O[23:0]}
N 140 210 160 210 {lab=CLK}
N 80 370 100 370 {lab=CLK}
N 90 390 100 390 {lab=VDD,VSS}
N 160 370 180 370 {lab=CLKB}
N 140 120 160 120 {lab=VDD,VSS}
N 140 150 160 150 {lab=SL[3:0]}
N 120 240 140 240 {lab=O[23:0]}
N 140 180 160 180 {lab=INIT}
N 730 150 750 150 {lab=M[23:0]}
N 580 490 590 490 {lab=VDD,VSS}
N 330 490 340 490 {lab=VDD,VSS}
N 440 170 590 170 {lab=D[15][23:0]}
N 440 190 590 190 {lab=D[14][23:0]}
N 440 210 590 210 {lab=D[13][23:0]}
N 440 230 590 230 {lab=D[12][23:0]}
N 440 250 590 250 {lab=D[11][23:0]}
N 440 270 590 270 {lab=D[10][23:0]}
N 440 290 590 290 {lab=D[9][23:0]}
N 440 310 590 310 {lab=D[8][23:0]}
N 440 330 590 330 {lab=D[7][23:0]}
N 440 350 590 350 {lab=D[6][23:0]}
N 440 370 590 370 {lab=D[5][23:0]}
N 440 390 590 390 {lab=D[4][23:0]}
N 440 410 590 410 {lab=D[3][23:0]}
N 440 430 590 430 {lab=D[2][23:0]}
N 440 450 590 450 {lab=D[1][23:0]}
N 440 470 590 470 {lab=D[0][23:0]}
N 570 150 590 150 {lab=SL[3:0]}
N 870 170 890 170 {lab=INIT}
N 870 150 890 150 {lab=M[23:0]}
N 880 210 890 210 {lab=VDD,VSS}
N 870 190 890 190 {lab=CLKB}
C {custom_devs/lab1_pin.sym} 1010 150 0 1 {name=g3 lab=O[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 210 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 80 370 0 0 {name=g7 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 90 390 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 370 0 1 {name=g9 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 150 0 1 {name=g11 lab=SL[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 120 240 0 0 {name=g12 lab=O[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 180 0 1 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 140 210 0 0 {name=g14 lab=CLK pinnumber=0}
C {diglib28/sym/BUF20_1X1.sym} 100 340 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 140 120 0 0 {name=g15 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 140 150 0 0 {name=g16 lab=SL[3:0] pinnumber=0}
C {custom_devs/opin.sym} 140 240 0 0 {name=g17 lab=O[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 140 180 0 0 {name=g18 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 200 50 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 160 120 0 1 {name=g20 lab=VDD,VSS pinnumber=1}
C {rom16_lib/sym/COEFFS_X0C24.sym} 340 140 0 0 {name=X2 circuit=async}
C {custom_devs/lab1_wire.sym} 570 250 0 0 {name=g26 lab=D[11][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 150 0 0 {name=g27 lab=SL[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 150 0 1 {name=g28 lab=M[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 580 490 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 170 0 0 {name=g30 lab=D[15][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 190 0 0 {name=g31 lab=D[14][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 210 0 0 {name=g32 lab=D[13][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 450 0 0 {name=g10 lab=D[1][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 470 0 0 {name=g34 lab=D[0][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 330 0 0 {name=g35 lab=D[7][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 310 0 0 {name=g36 lab=D[8][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 290 0 0 {name=g37 lab=D[9][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 270 0 0 {name=g38 lab=D[10][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 430 0 0 {name=g39 lab=D[2][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 410 0 0 {name=g40 lab=D[3][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 390 0 0 {name=g41 lab=D[4][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 370 0 0 {name=g42 lab=D[5][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 350 0 0 {name=g43 lab=D[6][23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 570 230 0 0 {name=g44 lab=D[12][23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 330 490 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_MX_16X24.sym} 590 120 0 0 {name=X1 circuit=async}
C {km_lib/sym/KM_RGE24.sym} 890 120 0 0 {name=RG1 circuit=sync}
C {custom_devs/lab1_pin.sym} 870 170 0 0 {name=g21 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 150 0 0 {name=g22 lab=M[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 880 210 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 190 0 0 {name=g24 lab=CLKB pinnumber=1}
