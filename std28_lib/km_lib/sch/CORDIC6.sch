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
N 90 530 110 530 {lab=CLK}
N 100 550 110 550 {lab=VDD,VSS}
N 170 530 190 530 {lab=CLKB}
N 120 290 140 290 {lab=X[23:0]}
N 140 170 160 170 {lab=VDD,VSS}
N 140 200 160 200 {lab=ACM[23:0]}
N 140 260 160 260 {lab=CLK}
N 140 230 160 230 {lab=INIT}
N 120 320 140 320 {lab=Y[23:0]}
N 890 360 910 360 {lab=CLKB}
N 900 380 910 380 {lab=VDD,VSS}
N 890 340 910 340 {lab=INIT}
N 1010 320 1030 320 {lab=SLCT[3:0]}
N 1020 220 1040 220 {lab=INIT}
N 1030 260 1040 260 {lab=VDD,VSS}
N 1020 240 1040 240 {lab=CLK}
N 850 190 870 190 {lab=SECTOR[0]}
N 850 210 870 210 {lab=SECTOR[1]}
N 860 230 870 230 {lab=VDD,VSS}
N 950 200 1040 200 {lab=SWP}
N 1060 440 1080 440 {lab=SECTOR[1]}
N 1060 460 1080 460 {lab=SECTOR[2]}
N 1070 480 1080 480 {lab=VDD,VSS}
N 730 330 750 330 {lab=SECTOR[0]}
N 740 350 750 350 {lab=VDD,VSS}
N 370 210 390 210 {lab=ACM[23:0]}
N 830 320 910 320 {lab=SL[3:0]}
N 370 530 390 530 {lab=CLKB}
N 380 550 390 550 {lab=VDD,VSS}
N 370 510 390 510 {lab=INIT}
N 370 490 390 490 {lab=SLCT[3:0]}
N 490 510 510 510 {lab=X0_[23:0]}
N 370 640 390 640 {lab=CLKB}
N 380 660 390 660 {lab=VDD,VSS}
N 370 620 390 620 {lab=INIT}
N 370 600 390 600 {lab=SLCT[3:0]}
N 490 620 510 620 {lab=Y0_[23:0]}
N 370 250 390 250 {lab=CLKB}
N 380 270 390 270 {lab=VDD,VSS}
N 370 230 390 230 {lab=INIT}
N 750 470 770 470 {lab=SWAP}
N 750 510 770 510 {lab=X0_[23:0]}
N 760 530 770 530 {lab=VDD,VSS}
N 750 490 770 490 {lab=Y0_[23:0]}
N 750 580 770 580 {lab=SWAP}
N 760 640 770 640 {lab=VDD,VSS}
N 750 600 770 600 {lab=X0_[23:0]}
N 750 620 770 620 {lab=Y0_[23:0]}
N 890 470 910 470 {lab=XS[23:0]}
N 890 580 910 580 {lab=YS[23:0]}
N 1190 220 1210 220 {lab=INIT}
N 1200 260 1210 260 {lab=VDD,VSS}
N 1190 240 1210 240 {lab=CLK}
N 1120 200 1210 200 {lab=SW_P}
N 1330 220 1340 220 {lab=VDD,VSS}
N 1400 200 1420 200 {lab=SWAP}
N 1290 200 1340 200 {lab=SW}
N 1080 710 1100 710 {lab=CLK}
N 1090 730 1100 730 {lab=VDD,VSS}
N 1080 590 1100 590 {lab=REV}
N 490 210 510 210 {lab=SECTOR[2:0],ACM_[20:0]}
N 730 310 750 310 {lab=ACM_[20:17]}
N 370 370 390 370 {lab=XINV,SECTOR[2:1],ACM_[16:0]}
N 370 410 390 410 {lab=CLKB}
N 380 430 390 430 {lab=VDD,VSS}
N 370 390 390 390 {lab=INIT}
N 490 370 510 370 {lab=XINVERT,YINVERT,REV,ZP[16:0]}
N 1080 570 1100 570 {lab=ZP[16:0]}
N 1080 610 1100 610 {lab=XINVERT}
N 1080 630 1100 630 {lab=YINVERT}
N 1080 650 1100 650 {lab=XS[22:0]}
N 1080 670 1100 670 {lab=YS[22:0]}
N 1200 570 1220 570 {lab=X[23:0]}
N 1200 590 1220 590 {lab=Y[23:0]}
N 1080 690 1100 690 {lab=INIT}
C {custom_devs/lab1_pin.sym} 90 530 0 0 {name=p29 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 100 550 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 530 0 1 {name=g31 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 120 290 0 0 {name=g33 lab=X[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 200 0 1 {name=g47 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 260 0 1 {name=g48 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 230 0 1 {name=g49 lab=INIT pinnumber=1}
C {custom_devs/title.sym} 200 110 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/BUF20_1X1.sym} 110 500 0 0 {name=BUF1 spiceprefix=X}
C {custom_devs/opin.sym} 140 290 0 0 {name=g51 lab=X[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 140 170 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 140 200 0 0 {name=g53 lab=ACM[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 140 260 0 0 {name=g54 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 140 230 0 0 {name=g55 lab=INIT pinnumber=0}
C {custom_devs/lab1_pin.sym} 160 170 0 1 {name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 120 320 0 0 {name=g6 lab=Y[23:0] pinnumber=1}
C {custom_devs/opin.sym} 140 320 0 0 {name=g32 lab=Y[23:0] pinnumber=1}
C {km_lib/sym/KM_RGE4.sym} 910 290 0 0 {name=X3 circuit=sync}
C {custom_devs/lab1_pin.sym} 890 360 0 0 {name=g40 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 380 0 0 {name=g41 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 340 0 0 {name=g42 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 320 0 1 {name=g44 lab=SLCT[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 220 0 0 {name=g45 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 990 200 0 0 {name=g46 lab=SWP pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 260 0 0 {name=g56 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 240 0 0 {name=g57 lab=CLK pinnumber=1}
C {diglib28/sym/REG_3X1.sym} 1040 170 0 0 {name=REG}
C {diglib28/sym/EXOR1_2X1.sym} 870 170 0 0 {name=X7 spiceprefix=X circuit=async MODEL=DG_EXOR1_2X1}
C {custom_devs/lab1_pin.sym} 850 190 0 0 {name=g58 lab=SECTOR[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 210 0 0 {name=g59 lab=SECTOR[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 860 230 0 0 {name=g60 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 1080 420 0 0 {name=X8 spiceprefix=X circuit=async MODEL=DG_EXOR1_2X1}
C {custom_devs/lab1_pin.sym} 1060 440 0 0 {name=g66 lab=SECTOR[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 460 0 0 {name=g67 lab=SECTOR[2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 480 0 0 {name=g68 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 750 290 0 0 {name=XOR[3:0] spiceprefix=X circuit=async MODEL=DG_EXOR1_2X1}
C {custom_devs/lab1_pin.sym} 730 330 0 0 {name=g75 lab=SECTOR[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 740 350 0 0 {name=g76 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 210 0 0 {name=g77 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 890 320 0 0 {name=g43 lab=SL[3:0] pinnumber=1}
C {km_lib/sym/LOOK_UP_X0C24.sym} 390 460 0 0 {name=X9 circuit=sync}
C {custom_devs/lab1_pin.sym} 370 530 0 0 {name=g74 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 550 0 0 {name=g78 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 510 0 0 {name=g79 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 490 0 0 {name=g80 lab=SLCT[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 510 0 1 {name=g81 lab=X0_[23:0] pinnumber=1}
C {km_lib/sym/LOOK_UP_Y0C24.sym} 390 570 0 0 {name=X4 circuit=sync}
C {custom_devs/lab1_pin.sym} 370 640 0 0 {name=g1 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 660 0 0 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 620 0 0 {name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 600 0 0 {name=g4 lab=SLCT[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 620 0 1 {name=g5 lab=Y0_[23:0] pinnumber=1}
C {km_lib/sym/KM_RGE24.sym} 390 180 0 0 {name=X5 circuit=sync}
C {custom_devs/lab1_pin.sym} 370 250 0 0 {name=g7 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 270 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 230 0 0 {name=g9 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 470 0 0 {name=g26 lab=SWAP pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 510 0 0 {name=g27 lab=X0_[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 530 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 490 0 0 {name=g82 lab=Y0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 580 0 0 {name=g83 lab=SWAP pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 640 0 0 {name=g84 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 600 0 0 {name=g85 lab=X0_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 620 0 0 {name=g86 lab=Y0_[23:0] pinnumber=1}
C {km_lib/sym/KM_MX_2X24.sym} 770 440 0 0 {name=RLSW spiceprefix=X}
C {km_lib/sym/KM_MX_2X24.sym} 770 550 0 0 {name=QDSW spiceprefix=X}
C {custom_devs/lab1_pin.sym} 910 470 0 1 {name=g92 lab=XS[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 580 0 1 {name=g93 lab=YS[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 220 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1200 260 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 240 0 0 {name=g13 lab=CLK pinnumber=1}
C {diglib28/sym/REG_3X1.sym} 1210 170 0 0 {name=REG3}
C {custom_devs/lab1_wire.sym} 1180 200 0 0 {name=g14 lab=SW_P pinnumber=1}
C {custom_devs/lab_pin2.sym} 1330 220 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF16_1X1.sym} 1340 170 0 0 {name=XUF2 spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1420 200 0 1 {name=g18 lab=SWAP pinnumber=1}
C {custom_devs/lab1_wire.sym} 1330 200 0 0 {name=g15 lab=SW pinnumber=1}
C {km_lib/sym/CORDIC_R16B.sym} 1100 540 0 0 {name=X6 spiceprefix=X circuit=async MODEL=CORDIC_R16B}
C {custom_devs/lab1_pin.sym} 1080 710 0 0 {name=g19 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 730 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 590 0 0 {name=g21 lab=REV pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 210 0 1 {name=g22 lab=SECTOR[2:0],ACM_[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 310 0 0 {name=g23 lab=ACM_[20:17] pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 370 0 0 {name=g10 lab=XINV,SECTOR[2:1],ACM_[16:0] pinnumber=1}
C {km_lib/sym/KM_RGE20.sym} 390 340 0 0 {name=X10 circuit=sync}
C {custom_devs/lab1_pin.sym} 370 410 0 0 {name=g25 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 430 0 0 {name=g50 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 390 0 0 {name=g87 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 370 0 1 {name=g88 lab=XINVERT,YINVERT,REV,ZP[16:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 570 0 0 {name=g89 lab=ZP[16:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 610 0 0 {name=g90 lab=XINVERT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 630 0 0 {name=g91 lab=YINVERT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 650 0 0 {name=g94 lab=XS[22:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 670 0 0 {name=g95 lab=YS[22:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 570 0 1 {name=g96 lab=X[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1220 590 0 1 {name=g97 lab=Y[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 690 0 0 {name=g98 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 450 0 1 {name=g61 lab=XINV pinnumber=1}
