v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
}
G {}
K {}
V {}
S {}
F {}
E {}
N 210 190 230 190 {lab=ADDR[7:0]}
N 210 205 230 205 {lab=INIT}
N 210 220 230 220 {lab=CLK}
N 190 240 210 240 {lab=SA[3:0]}
N 190 255 210 255 {lab=SB[3:0]}
N 190 270 210 270 {lab=SC[3:0]}
N 190 285 210 285 {lab=SD[3:0]}
N 210 305 230 305 {lab=VDD,VSS}
N 460 190 480 190 {lab=ADDR[7:0]}
N 460 210 480 210 {lab=INIT}
N 460 230 480 230 {lab=CLK}
N 560 190 580 190 {lab=A1[7:0]}
N 470 250 480 250 {lab=VDD,VSS}
N 760 190 780 190 {lab=A1[7:0]}
N 760 210 780 210 {lab=INIT}
N 760 230 780 230 {lab=CLK}
N 860 190 880 190 {lab=A2[7:0]}
N 770 250 780 250 {lab=VDD,VSS}
N 1060 190 1080 190 {lab=A2[7:0]}
N 1060 210 1080 210 {lab=INIT}
N 1060 230 1080 230 {lab=CLK}
N 1160 190 1180 190 {lab=A3[7:0]}
N 1070 250 1080 250 {lab=VDD,VSS}
N 460 340 480 340 {lab=A3[7:6]}
N 600 340 620 340 {lab=DA[3:0]}
N 470 360 480 360 {lab=VDD,VSS}
N 460 450 480 450 {lab=A3[5:4]}
N 600 450 620 450 {lab=DB[3:0]}
N 470 470 480 470 {lab=VDD,VSS}
N 460 560 480 560 {lab=A3[3:2]}
N 600 560 620 560 {lab=DC[3:0]}
N 470 580 480 580 {lab=VDD,VSS}
N 460 670 480 670 {lab=A3[1:0]}
N 600 670 620 670 {lab=DD[3:0]}
N 470 690 480 690 {lab=VDD,VSS}
N 760 340 780 340 {lab=DA[3:0]}
N 840 340 860 340 {lab=PA[3:0]}
N 770 360 780 360 {lab=VDD,VSS}
N 1220 340 1240 340 {lab=20*PA[3],20*PA[2],20*PA[1],20*PA[0]}
N 1300 340 1320 340 {lab=20*SA[3],20*SA[2],20*SA[1],20*SA[0]}
N 1230 360 1240 360 {lab=VDD,VSS}
N 760 450 780 450 {lab=DB[3:0]}
N 840 450 860 450 {lab=PB[3:0]}
N 770 470 780 470 {lab=VDD,VSS}
N 1220 450 1240 450 {lab=5*PB[3],5*PB[2],5*PB[1],5*PB[0]}
N 1300 450 1320 450 {lab=5*SB[3],5*SB[2],5*SB[1],5*SB[0]}
N 1230 470 1240 470 {lab=VDD,VSS}
N 1220 560 1240 560 {lab=2*DC[3],2*DC[2],2*DC[1],2*DC[0]}
N 1300 560 1320 560 {lab=2*SC[3],2*SC[2],2*SC[1],2*SC[0]}
N 1230 580 1240 580 {lab=VDD,VSS}
N 1220 670 1240 670 {lab=DD[3:0]}
N 1300 670 1320 670 {lab=SD[3:0]}
N 1230 690 1240 690 {lab=VDD,VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 210 190 0 0 {name=p1 lab=ADDR[7:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 190 0 1 {name=g1 lab=ADDR[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 205 0 0 {name=p2 lab=INIT pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 205 0 1 {name=g2 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 210 220 0 0 {name=p3 lab=CLK pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g3 lab=CLK pinnumber=1}
C {custom_devs/opin.sym} 210 240 0 0 {name=p4 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 240 0 0 {name=g4 lab=SA[3:0] pinnumber=1}
C {custom_devs/opin.sym} 210 255 0 0 {name=p5 lab=SB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 255 0 0 {name=g5 lab=SB[3:0] pinnumber=1}
C {custom_devs/opin.sym} 210 270 0 0 {name=p6 lab=SC[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 270 0 0 {name=g6 lab=SC[3:0] pinnumber=1}
C {custom_devs/opin.sym} 210 285 0 0 {name=p7 lab=SD[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 285 0 0 {name=g7 lab=SD[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 305 0 0 {name=p8 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 230 305 0 1 {name=g8 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/REG_3X1.sym} 480 160 0 0 {name=REG1[7:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 460 190 0 0 {name=g9 lab=ADDR[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 210 0 0 {name=g10 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 230 0 0 {name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 190 0 1 {name=g12 lab=A1[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 250 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/REG_3X1.sym} 780 160 0 0 {name=REG2[7:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 760 190 0 0 {name=g14 lab=A1[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 210 0 0 {name=g15 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 230 0 0 {name=g16 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 190 0 1 {name=g17 lab=A2[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 250 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/REG_3X1.sym} 1080 160 0 0 {name=REG3[7:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1060 190 0 0 {name=g19 lab=A2[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 210 0 0 {name=g20 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 230 0 0 {name=g21 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 190 0 1 {name=g22 lab=A3[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1070 250 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_DEC_2X4.sym} 480 310 0 0 {name=DECA spiceprefix=X}
C {custom_devs/lab1_pin.sym} 460 340 0 0 {name=g24 lab=A3[7:6] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 340 0 1 {name=g25 lab=DA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 360 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_DEC_2X4.sym} 480 420 0 0 {name=DECB spiceprefix=X}
C {custom_devs/lab1_pin.sym} 460 450 0 0 {name=g27 lab=A3[5:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 450 0 1 {name=g28 lab=DB[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 470 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_DEC_2X4.sym} 480 530 0 0 {name=DECC spiceprefix=X}
C {custom_devs/lab1_pin.sym} 460 560 0 0 {name=g30 lab=A3[3:2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 560 0 1 {name=g31 lab=DC[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 580 0 0 {name=g32 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_DEC_2X4.sym} 480 640 0 0 {name=DECD spiceprefix=X}
C {custom_devs/lab1_pin.sym} 460 670 0 0 {name=g33 lab=A3[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 670 0 1 {name=g34 lab=DD[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 690 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 780 310 0 0 {name=BUFA[3:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 760 340 0 0 {name=g36 lab=DA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 340 0 1 {name=g37 lab=PA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 360 0 0 {name=g38 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 1240 310 0 0 {name=DRVA[79:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1220 340 0 0 {name=g39 lab=20*PA[3],20*PA[2],20*PA[1],20*PA[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 340 0 1 {name=g40 lab=20*SA[3],20*SA[2],20*SA[1],20*SA[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 360 0 0 {name=g41 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF6_1X1.sym} 780 420 0 0 {name=BUFB[3:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 760 450 0 0 {name=g42 lab=DB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 450 0 1 {name=g43 lab=PB[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 770 470 0 0 {name=g44 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 1240 420 0 0 {name=DRVB[19:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1220 450 0 0 {name=g45 lab=5*PB[3],5*PB[2],5*PB[1],5*PB[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 450 0 1 {name=g46 lab=5*SB[3],5*SB[2],5*SB[1],5*SB[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 470 0 0 {name=g47 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF16_1X1.sym} 1240 530 0 0 {name=DRVC[7:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1220 560 0 0 {name=g48 lab=2*DC[3],2*DC[2],2*DC[1],2*DC[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 560 0 1 {name=g49 lab=2*SC[3],2*SC[2],2*SC[1],2*SC[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 580 0 0 {name=g50 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF8_1X1.sym} 1240 640 0 0 {name=DRVD[3:0] spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1220 670 0 0 {name=g51 lab=DD[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1320 670 0 1 {name=g52 lab=SD[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1230 690 0 0 {name=g53 lab=VDD,VSS pinnumber=1}
