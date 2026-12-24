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
N 410 380 430 380 {lab=CP,CN}
N 420 400 430 400 {lab=VDD,VSS}
N 410 360 430 360 {lab=INIT}
N 410 340 430 340 {lab=VDD}
N 410 320 430 320 {lab=D[3:0]}
N 410 300 430 300 {lab=LD}
N 810 300 830 300 {lab=LD}
N 810 320 830 320 {lab=D[7:4]}
N 810 340 830 340 {lab=COUT0}
N 810 380 830 380 {lab=CP,CN}
N 820 400 830 400 {lab=VDD,VSS}
N 810 360 830 360 {lab=INIT}
N 880 190 900 190 {lab=LD}
N 650 180 670 180 {lab=COUT0}
N 660 220 670 220 {lab=VDD,VSS}
N 650 200 670 200 {lab=COUT1}
N 730 190 820 190 {lab=LD_N}
N 810 210 820 210 {lab=VDD,VSS}
N 140 330 160 330 {lab=QP[7:0]}
N 140 360 160 360 {lab=QN[7:0]}
N 140 220 160 220 {lab=INIT}
N 140 300 160 300 {lab=LD}
N 140 160 170 160 {lab=VDD,VSS}
N 140 190 170 190 {lab=D[7:0]}
N 140 250 170 250 {lab=CLK}
N 440 210 450 210 {lab=VDD,VSS}
N 430 190 450 190 {lab=CLK}
N 510 200 530 200 {lab=CN}
N 510 180 530 180 {lab=CP}
N 570 380 590 380 {lab=COUT0}
N 570 340 590 340 {lab=QN[3:0]}
N 570 320 590 320 {lab=QP[3:0]}
N 970 380 990 380 {lab=COUT1}
N 970 340 990 340 {lab=QN[7:4]}
N 970 320 990 320 {lab=QP[7:4]}
C {custom_devs/lab1_pin.sym} 410 380 0 0 {\{name=g1 lab=CP,CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 420 400 0 0 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 360 0 0 {\{name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 340 0 0 {\{name=g4 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 320 0 0 {\{name=g5 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 300 0 0 {\{name=g6 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 320 0 1 {\{name=g7 lab=QP[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 340 0 1 {\{name=g8 lab=QN[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 380 0 1 {\{name=g9 lab=COUT0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 380 0 1 {\{name=g10 lab=COUT1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 320 0 1 {\{name=g11 lab=QP[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 990 340 0 1 {\{name=g12 lab=QN[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 300 0 0 {\{name=g13 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 320 0 0 {\{name=g14 lab=D[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 340 0 0 {\{name=g15 lab=COUT0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 380 0 0 {\{name=g16 lab=CP,CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 400 0 0 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 810 360 0 0 {\{name=g18 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 190 0 1 {\{name=g19 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 180 0 0 {\{name=g20 lab=COUT0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 220 0 0 {\{name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 200 0 0 {\{name=g22 lab=COUT1 pinnumber=1}
C {custom_devs/lab1_wire.sym} 775 190 0 0 {\{name=g23 lab=LD_N pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 210 0 0 {\{name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 330 0 0 {\{name=g25 lab=QP[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 360 0 0 {\{name=g26 lab=QN[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 220 0 1 {\{name=g27 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 300 0 0 {\{name=g28 lab=LD pinnumber=1}
C {custom_devs/lab_pin.sym} 170 160 0 1 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 190 0 1 {\{name=g33 lab=D[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 250 0 1 {\{name=g34 lab=CLK pinnumber=1}
C {km_lib/sym/KM_CNTR4E.sym} 430 270 0 0 {name=CNTR0}
C {km_lib/sym/KM_CNTR4E.sym} 830 270 0 0 {name=CNTR1}
C {diglib28/sym/NAND1_2X1.sym} 670 160 0 0 {name=NAND1}
C {diglib28/sym/INV4_1X1.sym} 820 160 0 0 {name=INV1}
C {custom_devs/ipin.sym} 140 220 0 0 {\{name=g35 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 160 330 0 0 {\{name=g36 lab=QP[7:0] pinnumber=1}
C {custom_devs/opin.sym} 160 360 0 0 {\{name=g37 lab=QN[7:0] pinnumber=1}
C {custom_devs/opin.sym} 160 300 0 0 {\{name=g38 lab=LD pinnumber=1}
C {custom_devs/ipin.sym} 140 160 0 0 {\{name=g39 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 140 190 0 0 {\{name=g40 lab=D[7:0] pinnumber=0}
C {custom_devs/title.sym} 250 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 140 250 0 0 {\{name=g41 lab=CLK pinnumber=0}
C {custom_devs/lab_pin2.sym} 440 210 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 450 160 0 0 {name=S2D2}
C {custom_devs/lab1_pin.sym} 430 190 0 0 {\{name=g28 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 180 0 1 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 200 0 1 {\{name=g24 lab=CN pinnumber=1}
