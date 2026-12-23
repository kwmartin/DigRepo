v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 390 420 410 420 {lab=CP,CN}
N 400 440 410 440 {lab=VDD,VSS}
N 390 400 410 400 {lab=INIT}
N 390 380 410 380 {lab=VDD}
N 390 360 410 360 {lab=D[3:0]}
N 390 340 410 340 {lab=LD}
N 790 340 810 340 {lab=LD}
N 790 360 810 360 {lab=D[7:4]}
N 790 380 810 380 {lab=COUT0}
N 790 420 810 420 {lab=CP,CN}
N 800 440 810 440 {lab=VDD,VSS}
N 790 400 810 400 {lab=INIT}
N 900 230 920 230 {lab=LD}
N 670 220 690 220 {lab=COUT0}
N 680 260 690 260 {lab=VDD,VSS}
N 670 240 690 240 {lab=COUT1}
N 750 230 840 230 {lab=LD_N}
N 830 250 840 250 {lab=VDD,VSS}
N 1890 180 1910 180 {lab=QP[7:0]}
N 1890 210 1910 210 {lab=QN[7:0]}
N 270 160 290 160 {lab=INIT}
N 1890 150 1910 150 {lab=LD}
N 270 100 300 100 {lab=VDD,VSS}
N 270 130 300 130 {lab=D[7:0]}
N 270 190 300 190 {lab=CLK}
N 460 250 470 250 {lab=VDD,VSS}
N 450 230 470 230 {lab=CLK}
N 530 240 550 240 {lab=CN}
N 530 220 550 220 {lab=CP}
C {custom_devs/lab1_pin.sym} 390 420 0 0 {\{name=g1 lab=CP,CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 400 440 0 0 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 400 0 0 {\{name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 380 0 0 {\{name=g4 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 360 0 0 {\{name=g5 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 340 0 0 {\{name=g6 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 360 0 1 {\{name=g7 lab=QP[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 380 0 1 {\{name=g8 lab=QN[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 570 420 0 1 {\{name=g9 lab=COUT0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 420 0 1 {\{name=g10 lab=COUT1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 360 0 1 {\{name=g11 lab=QP[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 380 0 1 {\{name=g12 lab=QN[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 340 0 0 {\{name=g13 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 360 0 0 {\{name=g14 lab=D[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 380 0 0 {\{name=g15 lab=COUT0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 420 0 0 {\{name=g16 lab=CP,CN pinnumber=1}
C {custom_devs/lab_pin2.sym} 800 440 0 0 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 400 0 0 {\{name=g18 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 230 0 1 {\{name=g19 lab=LD pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 220 0 0 {\{name=g20 lab=COUT0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 260 0 0 {\{name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 240 0 0 {\{name=g22 lab=COUT1 pinnumber=1}
C {custom_devs/lab1_wire.sym} 795 230 0 0 {\{name=g23 lab=LD_N pinnumber=1}
C {custom_devs/lab_pin2.sym} 830 250 0 0 {\{name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1890 180 0 0 {\{name=g25 lab=QP[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1890 210 0 0 {\{name=g26 lab=QN[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 290 160 0 1 {\{name=g27 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1890 150 0 0 {\{name=g28 lab=LD pinnumber=1}
C {custom_devs/lab_pin2.sym} 300 100 0 1 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 130 0 1 {\{name=g33 lab=D[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 300 190 0 1 {\{name=g34 lab=CLK pinnumber=1}
C {km_lib/sym/KM_CNTR4E.sym} 410 310 0 0 {name=CNTR0}
C {km_lib/sym/KM_CNTR4E.sym} 810 310 0 0 {name=CNTR1}
C {diglib28/sym/NAND1_2X1.sym} 690 200 0 0 {name=NAND1 MODEL=DG_NAND2_2X1}
C {diglib28/sym/INV4_1X1.sym} 840 200 0 0 {name=INV1}
C {custom_devs/ipin.sym} 270 160 0 0 {\{name=g35 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 1910 180 0 0 {\{name=g36 lab=QP[7:0] pinnumber=1}
C {custom_devs/opin.sym} 1910 210 0 0 {\{name=g37 lab=QN[7:0] pinnumber=1}
C {custom_devs/opin.sym} 1910 150 0 0 {\{name=g38 lab=LD pinnumber=1}
C {custom_devs/ipin.sym} 270 100 0 0 {\{name=g39 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 270 130 0 0 {\{name=g40 lab=D[7:0] pinnumber=0}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 270 190 0 0 {\{name=g41 lab=CLK pinnumber=0}
C {custom_devs/lab_pin2.sym} 460 250 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 470 200 0 0 {name=S2D2}
C {custom_devs/lab1_pin.sym} 450 230 0 0 {\{name=g28 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 220 0 1 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 240 0 1 {\{name=g24 lab=CN pinnumber=1}
N 550 420 570 420 {lab=COUT0}
N 550 380 570 380 {lab=QN[3:0]}
N 550 360 570 360 {lab=QP[3:0]}
N 950 420 970 420 {lab=COUT1}
N 950 380 970 380 {lab=QN[7:4]}
N 950 360 970 360 {lab=QP[7:4]}
