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
N 250 95 270 95 {lab=VDD,VSS}
N 1965 125 1985 125 {lab=OUT}
N 250 125 270 125 {lab=S[3:0]}
N 250 155 270 155 {lab=D[15:0]}
N 940 370 960 370 {lab=DA[3]}
N 750 410 760 410 {lab=VDD,VSS}
N 740 390 760 390 {lab=D[15:12]}
N 740 370 760 370 {lab=SA_[3:0]}
N 690 220 700 220 {lab=VDD,VSS}
N 680 200 700 200 {lab=S[1:0]}
N 940 200 960 200 {lab=SA_[3:0]}
N 1310 880 1470 880 {lab=SB_[3:0]}
N 1060 900 1070 900 {lab=VDD,VSS}
N 740 480 760 480 {lab=SA_[3:0]}
N 750 520 760 520 {lab=VDD,VSS}
N 740 500 760 500 {lab=D[11:8]}
N 940 480 960 480 {lab=DA[2]}
N 940 590 960 590 {lab=DA[1]}
N 740 610 760 610 {lab=D[7:4]}
N 750 630 760 630 {lab=VDD,VSS}
N 740 590 760 590 {lab=SA_[3:0]}
N 940 690 960 690 {lab=DA[0]}
N 740 710 760 710 {lab=D[3:0]}
N 750 730 760 730 {lab=VDD,VSS}
N 740 690 760 690 {lab=SA_[3:0]}
N 1650 880 1670 880 {lab=OUT}
N 1460 920 1470 920 {lab=VDD,VSS}
N 640 1020 660 1020 {lab=INIT}
N 640 880 660 880 {lab=S[3:2]}
N 650 940 660 940 {lab=VDD,VSS}
N 640 1000 660 1000 {lab=DA[3:0]}
N 650 1060 660 1060 {lab=VDD,VSS}
N 640 1040 660 1040 {lab=CLK}
N 640 920 660 920 {lab=CLK}
N 640 900 660 900 {lab=INIT}
N 940 1000 1330 1000 {lab=DA_[3:0]}
N 1330 900 1330 1000 {lab=DA_[3:0]}
N 1330 900 1470 900 {lab=DA_[3:0]}
N 940 880 1070 880 {lab=S_[3:2]}
N 250 185 270 185 {lab=CLK}
N 250 215 270 215 {lab=INIT}
N 820 200 940 200 {lab=SA_[3:0]}
N 1190 880 1310 880 {lab=SB_[3:0]}
N 800 880 940 880 {lab=S_[3:2]}
N 800 1000 940 1000 {lab=DA_[3:0]}
C {custom_devs/lab_pin2.sym} 270 95 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1965 125 0 0 {\{name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 125 0 1 {\{name=g3 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 155 0 1 {\{name=g4 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 370 0 1 {\{name=g5 lab=DA[3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 410 0 0 {\{name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 390 0 0 {\{name=g7 lab=D[15:12] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 370 0 0 {\{name=g8 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 220 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 200 0 0 {\{name=g10 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 200 0 1 {\{name=g11 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1390 880 0 0 {\{name=g12 lab=SB_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1060 900 0 0 {\{name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 480 0 0 {\{name=g14 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 520 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 500 0 0 {\{name=g16 lab=D[11:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 480 0 1 {\{name=g17 lab=DA[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 590 0 1 {\{name=g18 lab=DA[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 610 0 0 {\{name=g19 lab=D[7:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 630 0 0 {\{name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 590 0 0 {\{name=g21 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 690 0 1 {\{name=g22 lab=DA[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 710 0 0 {\{name=g23 lab=D[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 730 0 0 {\{name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 690 0 0 {\{name=g25 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1670 880 0 1 {\{name=g26 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1460 920 0 0 {\{name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 1020 0 0 {\{name=g28 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 880 0 0 {\{name=g29 lab=S[3:2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 650 940 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 1000 0 0 {\{name=g31 lab=DA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 650 1060 0 0 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 1040 0 0 {\{name=g33 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 920 0 0 {\{name=g34 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 900 0 0 {\{name=g35 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1330 950 0 1 {\{name=g36 lab=DA_[3:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1005 880 0 0 {\{name=g37 lab=S_[3:2] pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 1985 125 0 0 {\{name=g38 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 250 95 0 0 {\{name=g39 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 250 125 0 0 {\{name=g40 lab=S[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 250 155 0 0 {\{name=g41 lab=D[15:0] pinnumber=0}
C {km_lib/sym/KM_MX_4X1.sym} 760 340 0 0 {name=MX3}
C {km_lib/sym/KM_DEC_2X4.sym} 700 170 0 0 {name=DECA}
C {km_lib/sym/KM_DEC_2X4.sym} 1070 850 0 0 {name=DECB}
C {km_lib/sym/KM_MX_4X1.sym} 760 450 0 0 {name=MX2}
C {km_lib/sym/KM_MX_4X1.sym} 760 560 0 0 {name=MX1}
C {km_lib/sym/KM_MX_4X1.sym} 760 660 0 0 {name=MX0}
C {km_lib/sym/KM_MX_4X1.sym} 1470 850 0 0 {name=MX_OUT}
C {km_lib/sym/KM_RG4B.sym} 660 970 0 0 {name=REG2}
C {km_lib/sym/KM_RG2B.sym} 660 850 0 0 {name=REG1}
C {custom_devs/ipin.sym} 250 185 0 0 {name=p_add0 lab=CLK}
C {custom_devs/lab1_pin.sym} 270 185 0 1 {name=l_add0 lab=CLK}
C {custom_devs/ipin.sym} 250 215 0 0 {name=p_add1 lab=INIT}
C {custom_devs/lab1_pin.sym} 270 215 0 1 {name=l_add1 lab=INIT}
