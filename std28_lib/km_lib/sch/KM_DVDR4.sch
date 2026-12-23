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
N 950 570 1040 570 {lab=ND2}
N 830 580 910 580 {lab=ND1}
N 750 570 770 570 {lab=QN[2]}
N 1020 550 1040 550 {lab=QN[0]}
N 1030 590 1040 590 {lab=VDD,VSS}
N 900 600 910 600 {lab=VDD,VSS}
N 890 560 910 560 {lab=QP[1]}
N 760 610 770 610 {lab=VDD,VSS}
N 750 590 770 590 {lab=QN[3]}
N 1100 560 1160 560 {lab=ND3}
N 1150 580 1160 580 {lab=VDD,VSS}
N 1220 560 1240 560 {lab=COUT}
N 150 300 170 300 {lab=COUT}
N 150 180 170 180 {lab=INIT}
N 150 150 180 150 {lab=VDD,VSS}
N 150 240 170 240 {lab=QP[3:0]}
N 150 210 180 210 {lab=CLK}
N 150 270 170 270 {lab=QN[3:0]}
N 290 440 300 440 {lab=VDD,VSS}
N 280 400 300 400 {lab=INIT}
N 750 230 760 230 {lab=VDD,VSS}
N 740 210 760 210 {lab=CLK}
N 820 210 840 210 {lab=CLKB}
N 280 420 300 420 {lab=CLKB}
N 280 380 300 380 {lab=QN[0]}
N 490 460 500 460 {lab=VDD,VSS}
N 480 420 500 420 {lab=INIT}
N 480 440 500 440 {lab=CLKB}
N 620 320 640 320 {lab=QP[0]}
N 630 340 640 340 {lab=VDD,VSS}
N 620 300 640 300 {lab=QP[1]}
N 580 420 600 420 {lab=QN[1]}
N 580 400 600 400 {lab=QP[1]}
N 750 460 760 460 {lab=VDD,VSS}
N 740 420 760 420 {lab=INIT}
N 740 440 760 440 {lab=CLKB}
N 840 420 860 420 {lab=QN[2]}
N 840 400 860 400 {lab=QP[2]}
N 380 400 500 400 {lab=QN[0]}
N 380 380 400 380 {lab=QP[0]}
N 680 310 720 310 {lab=T_2}
N 720 310 720 400 {lab=T_2}
N 720 400 760 400 {lab=T_2}
N 940 320 1040 320 {lab=N1143}
N 860 310 880 310 {lab=QN[1]}
N 1030 340 1040 340 {lab=VDD,VSS}
N 1020 300 1040 300 {lab=QP[0]}
N 870 350 880 350 {lab=VDD,VSS}
N 860 330 880 330 {lab=QN[2]}
N 1200 460 1210 460 {lab=VDD,VSS}
N 1190 420 1210 420 {lab=INIT}
N 1190 440 1210 440 {lab=CLKB}
N 1290 420 1310 420 {lab=QN[3]}
N 1290 400 1310 400 {lab=QP[3]}
N 1080 310 1180 310 {lab=T_3}
N 1180 310 1180 400 {lab=T_3}
N 1180 400 1210 400 {lab=T_3}
C {custom_devs/lab1_wire.sym} 995 570 0 0 {\{name=g27 lab=ND2 pinnumber=1}
C {custom_devs/lab1_wire.sym} 870 580 0 0 {\{name=g28 lab=ND1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 570 0 0 {\{name=g29 lab=QN[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 550 0 0 {\{name=g30 lab=QN[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 590 0 0 {\{name=g31 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 900 600 0 0 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 560 0 0 {\{name=g33 lab=QP[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 610 0 0 {\{name=g34 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 590 0 0 {\{name=g35 lab=QN[3] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1130 560 0 0 {\{name=g36 lab=ND3 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1150 580 0 0 {\{name=g37 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1240 560 0 1 {\{name=g38 lab=COUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 300 0 0 {\{name=g39 lab=COUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 180 0 1 {\{name=g40 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 180 150 0 1 {\{name=g41 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 240 0 0 {\{name=g44 lab=QP[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 210 0 1 {\{name=g45 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 270 0 0 {\{name=g46 lab=QN[3:0] pinnumber=1}
C {diglib28/sym/NAND2_2X1.sym} 1040 530 0 0 {name=NAND4}
C {diglib28/sym/NOR2_2X1.sym} 910 540 0 0 {name=NOR5}
C {diglib28/sym/NAND2_2X1.sym} 770 550 0 0 {name=NAND3}
C {diglib28/sym/INV4_1X1.sym} 1160 530 0 0 {name=INV_0}
C {custom_devs/opin.sym} 170 300 0 0 {\{name=g80 lab=COUT pinnumber=1}
C {custom_devs/ipin.sym} 150 180 0 0 {\{name=g81 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 150 150 0 0 {\{name=g82 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 230 60 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 170 240 0 0 {\{name=g84 lab=QP[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 150 210 0 0 {\{name=g86 lab=CLK pinnumber=0}
C {custom_devs/opin.sym} 170 270 0 0 {\{name=g87 lab=QN[3:0] pinnumber=1}
C {diglib28/sym/DR_3X2.sym} 300 350 0 0 {name=D0 spiceprefix=X circuit=sync}
C {custom_devs/lab_pin2.sym} 290 440 0 0 {\{name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 380 0 1 {\{name=g53 lab=QP[0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 390 400 2 0 {\{name=g54 lab=QN[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 400 0 0 {\{name=g50 lab=INIT pinnumber=1}
C {diglib28/sym/BUF4_1X1.sym} 760 180 0 0 {name=X2 spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 750 230 0 0 {\{name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 210 0 0 {\{name=g50 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 210 0 1 {\{name=g30 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 420 0 0 {\{name=g50 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 380 0 0 {\{name=g50 lab=QN[0] pinnumber=1}
C {diglib28/sym/TER_3X2.sym} 500 370 0 0 {name=T1 spiceprefix=X circuit=sync}
C {custom_devs/lab_pin2.sym} 490 460 0 0 {\{name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 420 0 0 {\{name=g50 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 480 440 0 0 {\{name=g50 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 320 0 0 {\{name=g16 lab=QP[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 630 340 0 0 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 300 0 0 {\{name=g18 lab=QP[1] pinnumber=1}
C {diglib28/sym/NOR2_2X1.sym} 640 280 0 0 {name=NOR6}
C {custom_devs/lab1_pin.sym} 600 420 0 1 {\{name=g55 lab=QN[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 600 400 0 1 {\{name=g56 lab=QP[1] pinnumber=1}
C {diglib28/sym/TER_3X2.sym} 760 370 0 0 {name=T2 spiceprefix=X circuit=sync}
C {custom_devs/lab_pin2.sym} 750 460 0 0 {\{name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 420 0 0 {\{name=g50 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 440 0 0 {\{name=g50 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 420 0 1 {\{name=g55 lab=QN[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 400 0 1 {\{name=g56 lab=QP[2] pinnumber=1}
C {custom_devs/lab1_wire.sym} 720 310 0 1 {\{name=g19 lab=T_2 pinnumber=1}
C {custom_devs/lab1_wire.sym} 460 400 0 1 {\{name=g19 lab=T_1 pinnumber=1}
C {custom_devs/lab1_wire.sym} 990 320 0 0 {\{name=g20 lab=N1143 pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 310 0 0 {\{name=g21 lab=QN[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 340 0 0 {\{name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 300 0 0 {\{name=g23 lab=QP[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 350 0 0 {\{name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 860 330 0 0 {\{name=g25 lab=QN[2] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1140 310 0 0 {\{name=g26 lab=T_3 pinnumber=1}
C {diglib28/sym/NOR2_2X1.sym} 1040 280 0 0 {name=NOR7}
C {diglib28/sym/NAND2_2X1.sym} 880 290 0 0 {name=NAND5}
C {diglib28/sym/TER_3X2.sym} 1210 370 0 0 {name=T3 spiceprefix=X circuit=sync}
C {custom_devs/lab_pin2.sym} 1200 460 0 0 {\{name=g47 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 420 0 0 {\{name=g50 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 440 0 0 {\{name=g50 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 420 0 1 {\{name=g55 lab=QN[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1310 400 0 1 {\{name=g56 lab=QP[3] pinnumber=1}
