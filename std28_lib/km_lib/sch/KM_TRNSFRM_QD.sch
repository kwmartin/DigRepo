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
N 280 300 300 300 {lab=QD[1:0]}
N 660 390 860 390 {lab=RL_[19:0]}
N 1000 370 1020 370 {lab=RLO_[19:0]}
N 1000 390 1020 390 {lab=COR}
N 840 370 860 370 {lab=RINV}
N 850 410 860 410 {lab=VDD,VSS}
N 1000 280 1010 280 {lab=VDD,VSS}
N 990 240 1010 240 {lab=QD[1]}
N 990 260 1010 260 {lab=QD[0]}
N 520 390 540 390 {lab=SWAP}
N 520 430 540 430 {lab=QDI[19:0]}
N 530 450 540 450 {lab=VDD,VSS}
N 520 410 540 410 {lab=RLI[19:0]}
N 1180 270 1190 270 {lab=VDD,VSS}
N 1250 250 1270 250 {lab=RINV}
N 1180 370 1190 370 {lab=VDD,VSS}
N 1250 350 1270 350 {lab=QINV}
N 1170 350 1190 350 {lab=QD[1]}
N 1090 250 1190 250 {lab=N1152}
N 520 530 540 530 {lab=SWAP}
N 530 590 540 590 {lab=VDD,VSS}
N 520 550 540 550 {lab=QDI[19:0]}
N 520 570 540 570 {lab=RLI[19:0]}
N 660 530 860 530 {lab=QD_[19:0]}
N 1000 510 1020 510 {lab=QDO_[19:0]}
N 850 550 860 550 {lab=VDD,VSS}
N 840 510 860 510 {lab=QINV}
N 1000 530 1020 530 {lab=COQ}
N 1090 640 1110 640 {lab=RLO_[20:0]}
N 1090 680 1110 680 {lab=CLK}
N 1100 700 1110 700 {lab=VDD,VSS}
N 1090 660 1110 660 {lab=INIT}
N 1250 640 1270 640 {lab=RLO[20:0]}
N 1090 790 1110 790 {lab=INIT}
N 1100 830 1110 830 {lab=VDD,VSS}
N 1090 810 1110 810 {lab=CLK}
N 1090 770 1110 770 {lab=QDO_[20:0]}
N 1250 770 1270 770 {lab=QDO[20:0]}
N 280 330 300 330 {lab=INIT}
N 280 360 300 360 {lab=CLK}
N 1170 440 1190 440 {lab=QD[0]}
N 1250 440 1270 440 {lab=SWAP}
N 1180 460 1190 460 {lab=VDD,VSS}
N 700 720 710 720 {lab=VDD,VSS}
N 540 720 550 720 {lab=VDD,VSS}
N 530 700 550 700 {lab=RINV}
N 750 690 770 690 {lab=RLO_[20]}
N 690 680 710 680 {lab=COR}
N 610 700 710 700 {lab=N1197}
N 680 820 700 820 {lab=COQ}
N 520 840 540 840 {lab=QINV}
N 690 860 700 860 {lab=VDD,VSS}
N 530 860 540 860 {lab=VDD,VSS}
N 740 830 760 830 {lab=QDO_[20]}
N 600 840 700 840 {lab=N1206}
N 280 210 300 210 {lab=VDD,VSS}
N 280 240 300 240 {lab=RLI[19:0]}
N 260 390 280 390 {lab=RLO[20:0]}
N 260 420 280 420 {lab=QDO[20:0]}
N 280 270 300 270 {lab=QDI[19:0]}
C {custom_devs/lab1_pin.sym} 300 300 0 1 {name=g1 lab=QD[1:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 770 390 0 0 {name=g2 lab=RL_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 370 0 1 {name=g3 lab=RLO_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 390 0 1 {name=g4 lab=COR pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 370 0 0 {name=g5 lab=RINV pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 410 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1000 280 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 240 0 0 {name=g8 lab=QD[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 260 0 0 {name=g9 lab=QD[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 390 0 0 {name=g10 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 430 0 0 {name=g11 lab=QDI[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 450 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 410 0 0 {name=g13 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 270 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 250 0 1 {name=g15 lab=RINV pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 370 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 350 0 1 {name=g17 lab=QINV pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 350 0 0 {name=g18 lab=QD[1] pinnumber=1}
C {custom_devs/lab_wire2.sym} 1170 250 0 0 {name=g19 lab=N1152 pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 530 0 0 {name=g20 lab=SWAP pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 590 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 550 0 0 {name=g22 lab=QDI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 570 0 0 {name=g23 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 770 530 0 0 {name=g24 lab=QD_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 510 0 1 {name=g25 lab=QDO_[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 550 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 510 0 0 {name=g27 lab=QINV pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 530 0 1 {name=g28 lab=COQ pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 640 0 0 {name=g29 lab=RLO_[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 680 0 0 {name=g30 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 700 0 0 {name=g31 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 660 0 0 {name=g32 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 640 0 1 {name=g33 lab=RLO[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 790 0 0 {name=g34 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 830 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 810 0 0 {name=g36 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 770 0 0 {name=g37 lab=QDO_[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 770 0 1 {name=g38 lab=QDO[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 330 0 1 {name=g39 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 360 0 1 {name=g40 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 440 0 0 {name=g41 lab=QD[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 440 0 1 {name=g42 lab=SWAP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 460 0 0 {name=g43 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 700 720 0 0 {name=g44 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 720 0 0 {name=g45 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 700 0 0 {name=g46 lab=RINV pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 690 0 1 {name=g47 lab=RLO_[20] pinnumber=1}
C {custom_devs/lab_wire2.sym} 690 680 0 0 {name=g48 lab=COR pinnumber=1}
C {custom_devs/lab1_wire.sym} 660 700 0 0 {name=g49 lab=N1197 pinnumber=1}
C {custom_devs/lab_wire2.sym} 680 820 0 0 {name=g50 lab=COQ pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 840 0 0 {name=g51 lab=QINV pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 860 0 0 {name=g52 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 860 0 0 {name=g53 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 830 0 1 {name=g54 lab=QDO_[20] pinnumber=1}
C {custom_devs/lab1_wire.sym} 650 840 0 0 {name=g55 lab=N1206 pinnumber=1}
C {custom_devs/lab_pin2.sym} 300 210 0 1 {name=g56 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 240 0 1 {name=g57 lab=RLI[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 390 0 0 {name=g58 lab=RLO[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 420 0 0 {name=g59 lab=QDO[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 270 0 1 {name=g60 lab=QDI[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 280 300 0 0 {name=g61 lab=QD[1:0] pinnumber=0}
C {km_lib/sym/KM_2CMPL20.sym} 860 340 0 0 {name=RLINV spiceprefix=X}
C {diglib28/sym/EXOR1_2X1.sym} 1010 220 0 0 {name=EXOR_0 spiceprefix=X}
C {km_lib/sym/KM_MX_2X20.sym} 540 360 0 0 {name=RLSW spiceprefix=X}
C {diglib28/sym/BUF16_1X1.sym} 1190 220 0 0 {name=BUF_1 spiceprefix=X}
C {diglib28/sym/BUF16_1X1.sym} 1190 320 0 0 {name=BUF_2 spiceprefix=X}
C {km_lib/sym/KM_MX_2X20.sym} 540 500 0 0 {name=QDSW spiceprefix=X}
C {km_lib/sym/KM_2CMPL20.sym} 860 480 0 0 {name=QDINV spiceprefix=X}
C {km_lib/sym/KM_RG21.sym} 1110 610 0 0 {name=REGR spiceprefix=X}
C {km_lib/sym/KM_RG21.sym} 1110 740 0 0 {name=REGQ spiceprefix=X}
C {custom_devs/ipin.sym} 280 330 0 0 {name=g62 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 280 360 0 0 {name=g63 lab=CLK pinnumber=0}
C {diglib28/sym/BUF16_1X1.sym} 1190 410 0 0 {name=BUF_3 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 710 660 0 0 {name=NOR0 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 550 670 0 0 {name=INV_4 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 540 810 0 0 {name=INV_5 spiceprefix=X}
C {diglib28/sym/NOR2_2X1.sym} 700 800 0 0 {name=NOR1 spiceprefix=X}
C {custom_devs/ipin.sym} 280 210 0 0 {name=g64 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 280 240 0 0 {name=g65 lab=RLI[19:0] pinnumber=0}
C {custom_devs/opin.sym} 280 390 0 0 {name=g66 lab=RLO[20:0] pinnumber=1}
C {custom_devs/opin.sym} 280 420 0 0 {name=g67 lab=QDO[20:0] pinnumber=1}
C {custom_devs/ipin.sym} 280 270 0 0 {name=g68 lab=QDI[19:0] pinnumber=0}
C {custom_devs/title.sym} 340 130 0 0 {name=l1 author="Kenneth Martin"}
