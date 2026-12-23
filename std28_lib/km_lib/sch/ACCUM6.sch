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
N 860 480 880 480 {lab=CLKB}
N 870 500 880 500 {lab=VDD,VSS}
N 450 500 460 500 {lab=VDD,VSS}
N 440 440 460 440 {lab=FRQ[15:0]}
N 440 460 460 460 {lab=R1R_[15:0]}
N 600 440 620 440 {lab=P1R}
N 600 420 620 420 {lab=G1R}
N 980 440 1000 440 {lab=R1R_[16:0]}
N 450 680 460 680 {lab=VDD,VSS}
N 440 620 460 620 {lab=FRQ[35:16]}
N 440 640 460 640 {lab=ACM[23:4]}
N 440 600 460 600 {lab=R1R_[16]}
N 600 620 620 620 {lab=P0R}
N 600 600 620 600 {lab=G0R}
N 600 660 620 660 {lab=C0R}
N 860 660 880 660 {lab=CLKB}
N 860 640 880 640 {lab=INIT}
N 870 680 880 680 {lab=VDD,VSS}
N 860 620 880 620 {lab=ADDR0R_[19:0],R1R_[15:12]}
N 980 620 1000 620 {lab=ACM[23:0]}
N 600 460 620 460 {lab=ADDR1R_[15:0]}
N 860 440 880 440 {lab=C1R,ADDR1R_[15:0]}
N 860 460 880 460 {lab=INIT}
N 600 480 620 480 {lab=C1R}
N 600 640 620 640 {lab=ADDR0R_[19:0]}
N 500 810 520 810 {lab=CLK}
N 510 830 520 830 {lab=VDD,VSS}
N 580 810 600 810 {lab=CLKB}
N 140 520 160 520 {lab=ACM[23:0]}
N 160 400 180 400 {lab=VDD,VSS}
N 160 430 180 430 {lab=FRQ[35:0]}
N 160 490 180 490 {lab=CLK}
N 160 460 180 460 {lab=INIT}
N 300 440 310 440 {lab=VDD,VSS}
N 370 420 460 420 {lab=ZRO}
C {custom_devs/lab1_pin.sym} 860 480 0 0 {name=g1 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 500 0 0 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 450 500 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 440 0 0 {name=g4 lab=FRQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 460 0 0 {name=g5 lab=R1R_[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 440 0 1 {name=g7 lab=P1R pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 420 0 1 {name=g8 lab=G1R pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 440 0 1 {name=g9 lab=R1R_[16:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 450 680 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 620 0 0 {name=g11 lab=FRQ[35:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 640 0 0 {name=g12 lab=ACM[23:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 600 0 0 {name=g13 lab=R1R_[16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 620 0 1 {name=g14 lab=P0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 600 0 1 {name=g15 lab=G0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 660 0 1 {name=g16 lab=C0R pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 660 0 0 {name=g18 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 640 0 0 {name=g19 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 680 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 620 0 0 {name=g21 lab=ADDR0R_[19:0],R1R_[15:12] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 620 0 1 {name=g22 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 460 0 1 {name=g23 lab=ADDR1R_[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 440 0 0 {name=g25 lab=C1R,ADDR1R_[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 460 0 0 {name=g26 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 480 0 1 {name=g27 lab=C1R pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 640 0 1 {name=g28 lab=ADDR0R_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 810 0 0 {name=g29 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 510 830 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 600 810 0 1 {name=g31 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 520 0 0 {name=g33 lab=ACM[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 430 0 1 {name=g47 lab=FRQ[35:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 490 0 1 {name=g48 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 460 0 1 {name=g49 lab=INIT pinnumber=1}
C {custom_devs/title.sym} 200 320 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/CLA20.sym} 460 570 0 0 {name=ADDR0R spiceprefix=X}
C {diglib28/sym/BUF16_1X1.sym} 520 780 0 0 {name=BUF1 spiceprefix=X}
C {custom_devs/opin.sym} 160 520 0 0 {name=g51 lab=ACM[23:0] pinnumber=1}
C {km_lib/sym/CLA16.sym} 460 390 0 0 {name=ADDR1R spiceprefix=X}
C {custom_devs/ipin.sym} 160 400 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 160 430 0 0 {name=g53 lab=FRQ[35:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 490 0 0 {name=g54 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 160 460 0 0 {name=g55 lab=INIT pinnumber=0}
C {km_lib/sym/KM_RGE24.sym} 880 590 0 0 {name=X5 circuit=sync}
C {km_lib/sym/KM_RGE17.sym} 880 410 0 0 {name=REG1R circuit=sync}
C {custom_devs/lab1_pin.sym} 180 400 0 1 {name=g17 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/TI_LO.sym} 310 390 0 0 {name=X1 spiceprefix=X circuit=async MODEL=DG_TILO}
C {custom_devs/lab_pin2.sym} 300 440 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 420 420 0 0 {name=p6 lab=ZRO pinnumber=1}
