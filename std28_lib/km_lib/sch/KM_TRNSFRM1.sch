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
N 540 580 560 580 {lab=RL[19:0]}
N 380 580 400 580 {lab=RLI[20]}
N 390 620 400 620 {lab=VDD,VSS}
N 730 280 740 280 {lab=VDD,VSS}
N 720 240 740 240 {lab=RLI[20]}
N 720 260 740 260 {lab=QDI[20]}
N 940 270 950 270 {lab=VDD,VSS}
N 1010 250 1030 250 {lab=SWAP}
N 540 720 560 720 {lab=QD[19:0]}
N 390 760 400 760 {lab=VDD,VSS}
N 380 720 400 720 {lab=QDI[20]}
N 1190 560 1210 560 {lab=RL_[19:0]}
N 1190 600 1210 600 {lab=CLK}
N 1200 620 1210 620 {lab=VDD,VSS}
N 1190 580 1210 580 {lab=INIT}
N 1350 560 1370 560 {lab=RLO[19:0]}
N 1190 720 1210 720 {lab=INIT}
N 1200 760 1210 760 {lab=VDD,VSS}
N 1190 740 1210 740 {lab=CLK}
N 1190 700 1210 700 {lab=QD_[19:0]}
N 1350 700 1370 700 {lab=QDO[19:0]}
N 170 300 190 300 {lab=INIT}
N 170 330 190 330 {lab=CLK}
N 740 700 760 700 {lab=SWAP}
N 750 620 760 620 {lab=VDD,VSS}
N 740 560 760 560 {lab=SWAP}
N 740 600 760 600 {lab=QD[19:0]}
N 750 760 760 760 {lab=VDD,VSS}
N 880 700 900 700 {lab=QD_[19:0]}
N 880 560 900 560 {lab=RL_[19:0]}
N 380 600 400 600 {lab=RLI[19:0]}
N 380 740 400 740 {lab=QDI[19:0]}
N 740 580 760 580 {lab=RL[19:0]}
N 740 740 760 740 {lab=RL[19:0]}
N 740 720 760 720 {lab=QD[19:0]}
N 150 420 170 420 {lab=QDR[1:0]}
N 910 360 920 360 {lab=VDD,VSS}
N 860 250 950 250 {lab=N1235}
N 860 250 860 340 {lab=N1235}
N 820 250 860 250 {lab=N1235}
N 860 340 920 340 {lab=N1235}
N 980 340 1000 340 {lab=QDR[0]}
N 910 460 920 460 {lab=VDD,VSS}
N 980 440 1000 440 {lab=QDR[1]}
N 900 440 920 440 {lab=QDI[20]}
N 170 210 190 210 {lab=VDD,VSS}
N 170 240 190 240 {lab=RLI[20:0]}
N 150 360 170 360 {lab=RLO[19:0]}
N 150 390 170 390 {lab=QDO[19:0]}
N 170 270 190 270 {lab=QDI[20:0]}
C {custom_devs/lab1_pin.sym} 560 580 0 1 {name=g1 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 580 0 0 {name=g2 lab=RLI[20] pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 620 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 280 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 240 0 0 {name=g5 lab=RLI[20] pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 260 0 0 {name=g6 lab=QDI[20] pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 270 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 250 0 1 {name=g8 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 720 0 1 {name=g9 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 760 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 720 0 0 {name=g11 lab=QDI[20] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 560 0 0 {name=g12 lab=RL_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 600 0 0 {name=g13 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 1200 620 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 580 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1370 560 0 1 {name=g16 lab=RLO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 720 0 0 {name=g17 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1200 760 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 740 0 0 {name=g19 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 700 0 0 {name=g20 lab=QD_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1370 700 0 1 {name=g21 lab=QDO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 300 0 1 {name=g22 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 330 0 1 {name=g23 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 700 0 0 {name=g24 lab=SWAP pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 620 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 560 0 0 {name=g26 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 600 0 0 {name=g27 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 760 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 700 0 1 {name=g29 lab=QD_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 560 0 1 {name=g30 lab=RL_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 600 0 0 {name=g31 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 740 0 0 {name=g32 lab=QDI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 580 0 0 {name=g33 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 740 0 0 {name=g34 lab=RL[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 720 0 0 {name=g35 lab=QD[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 420 0 0 {name=g36 lab=QDR[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 360 0 0 {name=g37 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 295 0 1 {name=g38 lab=N1235 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 340 0 1 {name=g39 lab=QDR[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 460 0 0 {name=g40 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 440 0 1 {name=g41 lab=QDR[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 440 0 0 {name=g42 lab=QDI[20] pinnumber=1}
C {custom_devs/lab_pin2.sym} 190 210 0 1 {name=g43 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 240 0 1 {name=g44 lab=RLI[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 360 0 0 {name=g45 lab=RLO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 390 0 0 {name=g46 lab=QDO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 270 0 1 {name=g47 lab=QDI[20:0] pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 740 220 0 0 {name=EXOR_0 spiceprefix=X}
C {diglib28/sym/BUF16_1X1.sym} 950 220 0 0 {name=BUF_1 spiceprefix=X}
C {custom_devs/ipin.sym} 170 300 0 0 {name=g48 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 170 330 0 0 {name=g49 lab=CLK pinnumber=0}
C {km_lib/sym/KM_MX_2X20.sym} 760 670 0 0 {name=QDSW spiceprefix=X}
C {km_lib/sym/KM_MX_2X20.sym} 760 530 0 0 {name=RLSW spiceprefix=X}
C {km_lib/sym/KM_RG20.sym} 1210 670 0 0 {name=REGQ spiceprefix=X}
C {km_lib/sym/KM_RG20.sym} 1210 530 0 0 {name=REGR spiceprefix=X}
C {km_lib/sym/KM_CMPL20.sym} 400 550 0 0 {name=RLINV spiceprefix=X}
C {km_lib/sym/KM_CMPL20.sym} 400 690 0 0 {name=QDINV spiceprefix=X}
C {custom_devs/opin.sym} 170 420 0 0 {name=g50 lab=QDR[1:0] pinnumber=1}
C {diglib28/sym/BUF8_1X1.sym} 920 310 0 0 {name=BUF_2 spiceprefix=X}
C {diglib28/sym/BUF8_1X1.sym} 920 410 0 0 {name=BUF_3 spiceprefix=X}
C {custom_devs/ipin.sym} 170 210 0 0 {name=g51 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 170 240 0 0 {name=g52 lab=RLI[20:0] pinnumber=0}
C {custom_devs/opin.sym} 170 360 0 0 {name=g53 lab=RLO[19:0] pinnumber=1}
C {custom_devs/opin.sym} 170 390 0 0 {name=g54 lab=QDO[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 170 270 0 0 {name=g55 lab=QDI[20:0] pinnumber=0}
C {custom_devs/title.sym} 230 130 0 0 {name=l1 author="Kenneth Martin"}
