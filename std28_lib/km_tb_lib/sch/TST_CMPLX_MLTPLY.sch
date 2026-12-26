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
N 1980 480 2000 480 {lab=DATA_OUT1[19:0]}
N 1680 470 1700 470 {lab=XR_[19:0]}
N 1690 510 1700 510 {lab=VDD,VSS}
N 1680 490 1700 490 {lab=CLKB}
N 560 640 580 640 {lab=CLK}
N 570 660 580 660 {lab=VDD,VSS}
N 640 640 660 640 {lab=CLKB}
N 1520 340 1540 340 {lab=CLKB}
N 1520 320 1540 320 {lab=INIT}
N 1530 360 1540 360 {lab=VDD,VSS}
N 1520 220 1540 220 {lab=XR_[19:0]}
N 1520 280 1540 280 {lab=XQ_[19:0]}
N 1520 240 1540 240 {lab=KR[15:0]_[24:0]}
N 1520 260 1540 260 {lab=QDK[1:0]}
N 1520 300 1540 300 {lab=KQ[15:0]_[24:0]}
N 1740 260 1760 260 {lab=OQ[23:0]}
N 1740 240 1760 240 {lab=OR[23:0]}
N 1740 300 1760 300 {lab=QD[1:0]}
N 1060 240 1080 240 {lab=QCOEF[20:1],C0R}
N 1060 220 1080 220 {lab=RCOEF[20:0]}
N 1060 280 1080 280 {lab=INITK}
N 1070 320 1080 320 {lab=VDD,VSS}
N 1060 300 1080 300 {lab=CLKB}
N 1260 300 1280 300 {lab=QDK[1:0]}
N 1260 260 1280 260 {lab=KR[15:0]_[23:0]}
N 1260 280 1280 280 {lab=KQ[15:0]_[23:0]}
N 1680 640 1700 640 {lab=XQ_[19:0]}
N 1690 680 1700 680 {lab=VDD,VSS}
N 1980 650 2000 650 {lab=DATA_OUT[19:0]}
N 1680 660 1700 660 {lab=CLKB}
N 1340 500 1360 500 {lab=XRN_[19:0]}
N 1160 480 1180 480 {lab=XR0_[19:0]}
N 1160 520 1180 520 {lab=CLKB}
N 1160 500 1180 500 {lab=INIT}
N 1170 540 1180 540 {lab=VDD,VSS}
N 1160 460 1180 460 {lab=OR[23:4]}
N 1340 480 1360 480 {lab=XR_[19:0]}
N 1340 650 1360 650 {lab=XQ_[19:0]}
N 1160 630 1180 630 {lab=OQ[23:4]}
N 1170 710 1180 710 {lab=VDD,VSS}
N 1160 670 1180 670 {lab=INIT}
N 1160 690 1180 690 {lab=CLKB}
N 1340 670 1360 670 {lab=XQN_[19:0]}
N 910 670 920 670 {lab=VDD,VSS}
N 1680 790 1700 790 {lab=XQ_[19:0]}
N 1690 830 1700 830 {lab=VDD,VSS}
N 1680 810 1700 810 {lab=CLKB}
N 1680 770 1700 770 {lab=XR_[19:0]}
N 1980 800 2000 800 {lab=ROUT[19:0]}
N 620 270 630 270 {lab=VDD,VSS}
N 610 210 630 210 {lab=RG0[17:0]}
N 610 230 630 230 {lab=RL_[17:0]}
N 610 190 630 190 {lab=VSS}
N 770 210 790 210 {lab=P0R}
N 770 190 790 190 {lab=G0R}
N 770 250 790 250 {lab=C0R}
N 710 430 730 430 {lab=RLN_[17:0]}
N 570 450 590 450 {lab=CLKB}
N 570 430 590 430 {lab=INIT}
N 580 470 590 470 {lab=VDD,VSS}
N 570 390 590 390 {lab=ADDR0R_[17:0]}
N 710 410 730 410 {lab=RL_[17:0]}
N 770 230 790 230 {lab=ADDR0R_[17:0]}
N 980 650 1180 650 {lab=XQ0_[19:0]}
C {custom_devs/lab1_pin.sym} 2000 480 0 1 {name=g1 lab=DATA_OUT1[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 470 0 0 {name=g2 lab=XR_[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1690 510 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 490 0 0 {name=g4 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 640 0 0 {name=g5 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 570 660 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 640 0 1 {name=g7 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 340 0 0 {name=g8 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 320 0 0 {name=g9 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1530 360 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 220 0 0 {name=g11 lab=XR_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 280 0 0 {name=g12 lab=XQ_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 240 0 0 {name=g13 lab=KR[15:0]_[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 260 0 0 {name=g14 lab=QDK[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1520 300 0 0 {name=g15 lab=KQ[15:0]_[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 260 0 1 {name=g16 lab=OQ[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 240 0 1 {name=g17 lab=OR[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1760 300 0 1 {name=g18 lab=QD[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 240 0 0 {name=g19 lab=QCOEF[20:1],C0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 220 0 0 {name=g20 lab=RCOEF[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 280 0 0 {name=g21 lab=INITK pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 320 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 300 0 0 {name=g23 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1280 300 0 1 {name=g24 lab=QDK[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1280 260 0 1 {name=g25 lab=KR[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1280 280 0 1 {name=g26 lab=KQ[15:0]_[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 640 0 0 {name=g27 lab=XQ_[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1690 680 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 650 0 1 {name=g29 lab=DATA_OUT[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 660 0 0 {name=g30 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 500 0 1 {name=g31 lab=XRN_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 480 0 0 {name=g32 lab=XR0_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 520 0 0 {name=g33 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 500 0 0 {name=g34 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1170 540 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 460 0 0 {name=g36 lab=OR[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 480 0 1 {name=g37 lab=XR_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 650 0 1 {name=g38 lab=XQ_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 630 0 0 {name=g39 lab=OQ[23:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1170 710 0 0 {name=g40 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 670 0 0 {name=g41 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 690 0 0 {name=g42 lab=CLKB pinnumber=1}
C {custom_devs/lab1_wire.sym} 1085 650 0 0 {name=g43 lab=XQ0_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 670 0 1 {name=g44 lab=XQN_[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 670 0 0 {name=g45 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 790 0 0 {name=g46 lab=XQ_[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1690 830 0 0 {name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 810 0 0 {name=g48 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1680 770 0 0 {name=g49 lab=XR_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 800 0 1 {name=g50 lab=ROUT[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 270 0 0 {name=g51 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 210 0 0 {name=g52 lab=RG0[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 230 0 0 {name=g53 lab=RL_[17:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 610 190 0 0 {name=g54 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 210 0 1 {name=g55 lab=P0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 190 0 1 {name=g56 lab=G0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 250 0 1 {name=g57 lab=C0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 430 0 1 {name=g58 lab=RLN_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 450 0 0 {name=g59 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 430 0 0 {name=g60 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 580 470 0 0 {name=g61 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 390 0 0 {name=g62 lab=ADDR0R_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 410 0 1 {name=g63 lab=RL_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 230 0 1 {name=g64 lab=ADDR0R_[17:0] pinnumber=1}
C {km_lib/sym/OUT_BUS20.sym} 1700 440 0 0 {name=DATR spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 580 610 0 0 {name=BUF_0 spiceprefix=X}
C {km_lib/sym/KM_CMPLX_MULT3.sym} 1540 190 0 0 {name=CXMLT3 spiceprefix=X}
C {km_lib/sym/KM_COEFF_GEN4.sym} 1080 190 0 0 {name=COEFF_GNRT spiceprefix=X}
C {km_lib/sym/OUT_BUS20.sym} 1700 610 0 0 {name=DATQ spiceprefix=X}
C {km_lib/sym/KM_REGS20.sym} 1180 430 0 0 {name=REGR spiceprefix=X}
C {km_lib/sym/KM_REGS20.sym} 1180 600 0 0 {name=REGQ spiceprefix=X}
C {diglib28/sym/TI_LO.sym} 920 620 0 0 {name=TILO[19:0] spiceprefix=X}
C {km_lib/sym/QD_BUS20.sym} 1700 740 0 0 {name=QDBS spiceprefix=X}
C {km_lib/sym/CLA18.sym} 630 160 0 0 {name=ADDR0R spiceprefix=X}
C {km_lib/sym/KM_REGS18.sym} 590 360 0 0 {name=REG0R spiceprefix=X}
C {custom_devs/ipin.sym} 160 170 0 0 {name=p1 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 160 200 0 0 {name=p2 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 160 230 0 0 {name=p3 lab=INITK pinnumber=0}
C {custom_devs/ipin.sym} 160 260 0 0 {name=p4 lab=KQ[15:0]_[24] pinnumber=0}
C {custom_devs/ipin.sym} 160 290 0 0 {name=p5 lab=KR[15:0]_[24] pinnumber=0}
C {custom_devs/ipin.sym} 160 320 0 0 {name=p6 lab=QCOEF[20:1] pinnumber=0}
C {custom_devs/ipin.sym} 160 350 0 0 {name=p7 lab=RCOEF[20:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 380 0 0 {name=p8 lab=RG0[17:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 410 0 0 {name=p9 lab=XR0_[19:0] pinnumber=0}
C {custom_devs/opin.sym} 160 470 0 0 {name=p10 lab=DATA_OUT[19:0] pinnumber=1}
C {custom_devs/opin.sym} 160 500 0 0 {name=p11 lab=DATA_OUT1[19:0] pinnumber=1}
C {custom_devs/opin.sym} 160 530 0 0 {name=p12 lab=G0R pinnumber=1}
C {custom_devs/opin.sym} 160 560 0 0 {name=p13 lab=OQ[3:0] pinnumber=1}
C {custom_devs/opin.sym} 160 590 0 0 {name=p14 lab=OR[3:0] pinnumber=1}
C {custom_devs/opin.sym} 160 620 0 0 {name=p15 lab=P0R pinnumber=1}
C {custom_devs/opin.sym} 160 650 0 0 {name=p16 lab=QD[1:0] pinnumber=1}
C {custom_devs/opin.sym} 160 680 0 0 {name=p17 lab=RLN_[17:0] pinnumber=1}
C {custom_devs/opin.sym} 160 710 0 0 {name=p18 lab=ROUT[19:0] pinnumber=1}
C {custom_devs/opin.sym} 160 740 0 0 {name=p19 lab=XQN_[19:0] pinnumber=1}
C {custom_devs/opin.sym} 160 770 0 0 {name=p20 lab=XRN_[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 440 0 0 {name=p21 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 170 90 0 0 {name=l1 author="Kenneth Martin"}
