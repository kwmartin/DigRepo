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
N 210 250 230 250 {lab=INIT}
N 210 280 230 280 {lab=CLK}
N 190 400 210 400 {lab=QDK[1:0]}
N 740 380 760 380 {lab=RC[19:0]}
N 980 270 1000 270 {lab=RC[19:0]}
N 560 440 580 440 {lab=CLKB}
N 570 460 580 460 {lab=VDD,VSS}
N 560 420 580 420 {lab=INIT}
N 1130 470 1150 470 {lab=KQ[15:0]_[23:0]}
N 970 490 990 490 {lab=CLKB}
N 970 470 990 470 {lab=INIT}
N 980 310 1000 310 {lab=CLKB}
N 990 330 1000 330 {lab=VDD,VSS}
N 980 510 990 510 {lab=VDD,VSS}
N 1140 290 1160 290 {lab=KR[15:0]_[23:0]}
N 980 290 1000 290 {lab=INIT}
N 560 360 580 360 {lab=RCOEF[20:0]}
N 560 380 580 380 {lab=QCOEF[20:0]}
N 970 450 990 450 {lab=QC[19:0]}
N 740 400 760 400 {lab=QC[19:0]}
N 740 420 760 420 {lab=QDK[1:0]}
N 740 230 760 230 {lab=CLKB}
N 670 250 680 250 {lab=VDD,VSS}
N 660 230 680 230 {lab=CLK}
N 210 310 230 310 {lab=VDD,VSS}
N 210 190 230 190 {lab=RCOEF[20:0]}
N 190 340 210 340 {lab=KR[15:0]_[23:0]}
N 190 370 210 370 {lab=KQ[15:0]_[23:0]}
N 210 220 230 220 {lab=QCOEF[20:0]}
N 980 250 1000 250 {lab=VDD}
N 970 430 990 430 {lab=VDD}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g1 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 280 0 1 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 400 0 0 {name=g3 lab=QDK[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 380 0 1 {name=g4 lab=RC[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 270 0 0 {name=g5 lab=RC[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 440 0 0 {name=g6 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 570 460 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 420 0 0 {name=g8 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 470 0 1 {name=g9 lab=KQ[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 490 0 0 {name=g10 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 470 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 310 0 0 {name=g12 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 330 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 980 510 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 290 0 1 {name=g15 lab=KR[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 290 0 0 {name=g16 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 360 0 0 {name=g17 lab=RCOEF[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 380 0 0 {name=g18 lab=QCOEF[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 450 0 0 {name=g19 lab=QC[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 400 0 1 {name=g20 lab=QC[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 420 0 1 {name=g21 lab=QDK[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 230 0 1 {name=g22 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 670 250 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 230 0 0 {name=g24 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 310 0 1 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 190 0 1 {name=g26 lab=RCOEF[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 340 0 0 {name=g27 lab=KR[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 370 0 0 {name=g28 lab=KQ[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g29 lab=QCOEF[20:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g30 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g31 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 210 400 0 0 {name=g32 lab=QDK[1:0] pinnumber=1}
C {km_lib/sym/KM_COEFF_GEN2.sym} 810 400 0 0 {name=QCOEFF_GEN spiceprefix=X}
C {km_lib/sym/KM_COEFF_GEN2.sym} 820 220 0 0 {name=RCOEFF_GEN spiceprefix=X}
C {km_lib/sym/KM_TRNSFRM1.sym} 580 330 0 0 {name=TRNF1 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 680 200 0 0 {name=BUF[0:1] spiceprefix=X}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g33 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g34 lab=RCOEF[20:0] pinnumber=0}
C {custom_devs/opin.sym} 210 340 0 0 {name=g35 lab=KR[15:0]_[23:0] pinnumber=1}
C {custom_devs/opin.sym} 210 370 0 0 {name=g36 lab=KQ[15:0]_[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g37 lab=QCOEF[20:0] pinnumber=0}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 980 250 0 0 {name=g38 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 430 0 0 {name=g39 lab=VDD pinnumber=1}
