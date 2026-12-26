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
N 540 540 560 540 {lab=RL[19:0]}
N 380 540 400 540 {lab=RLI[19]}
N 390 580 400 580 {lab=VDD,VSS}
N 540 680 560 680 {lab=QD[19:0]}
N 390 720 400 720 {lab=VDD,VSS}
N 380 680 400 680 {lab=QDI[19]}
N 170 260 190 260 {lab=INIT}
N 170 290 190 290 {lab=CLK}
N 810 660 830 660 {lab=SWAP}
N 820 580 830 580 {lab=VDD,VSS}
N 810 520 830 520 {lab=SWAP}
N 810 560 830 560 {lab=QD[19:0]}
N 820 720 830 720 {lab=VDD,VSS}
N 950 660 970 660 {lab=QDO[19:0]}
N 950 520 970 520 {lab=RLO[19:0]}
N 380 560 400 560 {lab=RLI[19:0]}
N 380 700 400 700 {lab=QDI[19:0]}
N 810 540 830 540 {lab=RL[19:0]}
N 810 700 830 700 {lab=RL[19:0]}
N 810 680 830 680 {lab=QD[19:0]}
N 900 400 920 400 {lab=QDI[19]}
N 910 420 920 420 {lab=VDD,VSS}
N 980 400 1000 400 {lab=QDR[1]}
N 980 300 1000 300 {lab=QDR[0]}
N 860 210 950 210 {lab=N1233}
N 820 210 860 210 {lab=N1233}
N 860 210 860 300 {lab=N1233}
N 860 300 920 300 {lab=N1233}
N 940 230 950 230 {lab=VDD,VSS}
N 910 320 920 320 {lab=VDD,VSS}
N 730 240 740 240 {lab=VDD,VSS}
N 720 200 740 200 {lab=RLI[19]}
N 720 220 740 220 {lab=QDI[19]}
N 1010 210 1030 210 {lab=SWAP}
N 150 380 170 380 {lab=QDR[1:0]}
N 170 170 190 170 {lab=VDD,VSS}
N 170 200 190 200 {lab=RLI[19:0]}
N 150 320 170 320 {lab=RLO[19:0]}
N 150 350 170 350 {lab=QDO[19:0]}
N 170 230 190 230 {lab=QDI[19:0]}
C {custom_devs/lab1_pin.sym} 560 540 0 1 {name=g1 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 540 0 0 {name=g2 lab=RLI[19] pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 580 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 680 0 1 {name=g4 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 720 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 680 0 0 {name=g6 lab=QDI[19] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 260 0 1 {name=g7 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 290 0 1 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 660 0 0 {name=g9 lab=SWAP pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 580 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 520 0 0 {name=g11 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 560 0 0 {name=g12 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 720 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 660 0 1 {name=g14 lab=QDO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 520 0 1 {name=g15 lab=RLO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 560 0 0 {name=g16 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 700 0 0 {name=g17 lab=QDI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 540 0 0 {name=g18 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 700 0 0 {name=g19 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 680 0 0 {name=g20 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 400 0 0 {name=g21 lab=QDI[19] pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 420 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 400 0 1 {name=g23 lab=QDR[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 300 0 1 {name=g24 lab=QDR[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 255 0 1 {name=g25 lab=N1233 pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 230 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 320 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 240 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 200 0 0 {name=g29 lab=RLI[19] pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 220 0 0 {name=g30 lab=QDI[19] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 210 0 1 {name=g31 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 380 0 0 {name=g32 lab=QDR[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 190 170 0 1 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 200 0 1 {name=g34 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 320 0 0 {name=g35 lab=RLO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 350 0 0 {name=g36 lab=QDO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 230 0 1 {name=g37 lab=QDI[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 170 260 0 0 {name=g38 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 170 290 0 0 {name=g39 lab=CLK pinnumber=0}
C {km_lib/sym/KM_MX_2X20.sym} 830 630 0 0 {name=QDSW spiceprefix=X}
C {km_lib/sym/KM_MX_2X20.sym} 830 490 0 0 {name=RLSW spiceprefix=X}
C {km_lib/sym/KM_CMPL20.sym} 400 510 0 0 {name=RLINV spiceprefix=X}
C {km_lib/sym/KM_CMPL20.sym} 400 650 0 0 {name=QDINV spiceprefix=X}
C {diglib28/sym/BUF8_1X1.sym} 920 370 0 0 {name=BUF_0 spiceprefix=X}
C {diglib28/sym/BUF8_1X1.sym} 920 270 0 0 {name=BUF_1 spiceprefix=X}
C {diglib28/sym/BUF16_1X1.sym} 950 180 0 0 {name=BUF_2 spiceprefix=X}
C {diglib28/sym/EXOR1_2X1.sym} 740 180 0 0 {name=EXOR_3 spiceprefix=X}
C {custom_devs/opin.sym} 170 380 0 0 {name=g40 lab=QDR[1:0] pinnumber=1}
C {custom_devs/ipin.sym} 170 170 0 0 {name=g41 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 170 200 0 0 {name=g42 lab=RLI[19:0] pinnumber=0}
C {custom_devs/opin.sym} 170 320 0 0 {name=g43 lab=RLO[19:0] pinnumber=1}
C {custom_devs/opin.sym} 170 350 0 0 {name=g44 lab=QDO[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 170 230 0 0 {name=g45 lab=QDI[19:0] pinnumber=0}
C {custom_devs/title.sym} 230 90 0 0 {name=l1 author="Kenneth Martin"}
